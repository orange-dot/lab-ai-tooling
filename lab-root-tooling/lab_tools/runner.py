from __future__ import annotations

import argparse
import json
import subprocess
import sys
import threading
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from .discovery import build_repo_index, get_lab_root, lookup_repo
from .evidence import build_bundle
from .runner_pipeline import (
    PIPELINE_OPERATION,
    PIPELINE_STATES,
    PipelineError,
    active_pipeline_for_target,
    apply_approval,
    load_or_create_runner_token,
    pipeline_public_result,
    resume_pipeline_runs,
    runner_token_path,
    start_pipeline,
    validate_pipeline_start,
)
from .smoke import run_smoke_command

ALLOWED_SANDBOXES = {"read-only", "workspace-write"}
READ_ONLY_OPERATIONS = {
    "lab.index",
    "lab.repo_status",
    "lab.smoke.dry_run",
    "lab.evidence_pack",
    "pc4.composition.audit",
}
WRITE_CAPABLE_OPERATIONS = {PIPELINE_OPERATION}
ALL_OPERATIONS = READ_ONLY_OPERATIONS | WRITE_CAPABLE_OPERATIONS
DEFAULT_PC4_REPO = "workspace/systems/pc4-microkit-studio"
IDEMPOTENCY_LOCK = threading.Lock()


class RunnerError(RuntimeError):
    pass


@dataclass(slots=True)
class OperationResult:
    result: Any
    stdout: str = ""
    stderr: str = ""
    exit_code: int = 0


def utc_now() -> str:
    return datetime.now(UTC).isoformat()


def run_root(root: Path) -> Path:
    return root / "runs" / "mamut-lab-runner"


def make_run_id(operation: str) -> str:
    safe_operation = operation.replace(".", "-").replace("_", "-")
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    return f"{stamp}-{safe_operation}-{uuid.uuid4().hex[:8]}"


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def idempotency_index_path(root: Path) -> Path:
    return run_root(root) / "idempotency.json"


def load_idempotency_index(root: Path) -> dict[str, str]:
    path = idempotency_index_path(root)
    if not path.exists():
        return {}
    payload = read_json(path)
    if not isinstance(payload, dict):
        return {}
    return {str(key): str(value) for key, value in payload.items()}


def remember_idempotency_key(root: Path, key: str, run_id: str) -> None:
    path = idempotency_index_path(root)
    index = load_idempotency_index(root)
    index[key] = run_id
    write_json(path, index)


def load_input_payload(args: argparse.Namespace) -> dict[str, Any]:
    if args.input_file and args.input_json:
        raise RunnerError("use either --input-file or --input-json, not both")
    if args.input_file:
        payload = json.loads(args.input_file.read_text(encoding="utf-8"))
    elif args.input_json:
        payload = json.loads(args.input_json)
    else:
        payload = {}
    if not isinstance(payload, dict):
        raise RunnerError("input payload must be a JSON object")
    return payload


def validate_request(raw_request: dict[str, Any]) -> dict[str, Any]:
    operation = raw_request.get("operation")
    if not isinstance(operation, str) or operation not in ALL_OPERATIONS:
        allowed = ", ".join(sorted(ALL_OPERATIONS))
        raise RunnerError(f"unsupported operation '{operation}'; allowed: {allowed}")

    sandbox = raw_request.get("sandbox", "read-only")
    if sandbox not in ALLOWED_SANDBOXES:
        raise RunnerError("sandbox must be read-only or workspace-write")
    if operation in READ_ONLY_OPERATIONS and sandbox != "read-only":
        raise RunnerError(f"{operation} only accepts sandbox=read-only")
    if operation == PIPELINE_OPERATION and sandbox == "workspace-write":
        raise RunnerError("mamut.codex_pipeline controls workspace-write per phase")

    inputs = raw_request.get("inputs", {})
    if inputs is None:
        inputs = {}
    if not isinstance(inputs, dict):
        raise RunnerError("inputs must be a JSON object")

    timeout = raw_request.get("timeout_seconds", 300)
    if not isinstance(timeout, int) or timeout < 1 or timeout > 3600:
        raise RunnerError("timeout_seconds must be an integer from 1 to 3600")

    request = {
        "operation": operation,
        "repo_selector": raw_request.get("repo_selector"),
        "sandbox": sandbox,
        "capabilities": raw_request.get("capabilities", []),
        "inputs": inputs,
        "approval_policy": raw_request.get("approval_policy", "none"),
        "timeout_seconds": timeout,
        "requested_at": raw_request.get("requested_at") or utc_now(),
    }
    if not isinstance(request["capabilities"], list):
        raise RunnerError("capabilities must be a list")
    if request["repo_selector"] is not None and not isinstance(request["repo_selector"], str):
        raise RunnerError("repo_selector must be a string when provided")
    return request


def create_job(
    root: Path, raw_request: dict[str, Any], *, idempotency_key: str | None = None
) -> tuple[str, Path, bool]:
    request = validate_request(raw_request)

    with IDEMPOTENCY_LOCK:
        if idempotency_key:
            existing = load_idempotency_index(root).get(idempotency_key)
            if existing:
                existing_dir = run_root(root) / existing
                if existing_dir.exists():
                    return existing, existing_dir, True

        if request["operation"] == PIPELINE_OPERATION:
            try:
                spec = validate_pipeline_start(root, request)
            except PipelineError as exc:
                raise RunnerError(str(exc)) from exc
            busy = active_pipeline_for_target(root, spec.target)
            if busy:
                raise RunnerError(f"target {spec.target!r} already has active pipeline {busy}")

        run_id = make_run_id(request["operation"])
        job_dir = run_root(root) / run_id
        job_dir.mkdir(parents=True, exist_ok=False)
        if idempotency_key:
            remember_idempotency_key(root, idempotency_key, run_id)

    write_json(job_dir / "input.json", request)
    write_json(job_dir / "approvals.json", [])
    write_json(job_dir / "artifacts.json", {"run_dir": str(job_dir), "created_at": utc_now()})
    write_json(
        job_dir / "status.json",
        {
            "run_id": run_id,
            "operation": request["operation"],
            "state": "queued",
            "created_at": utc_now(),
            "started_at": None,
            "ended_at": None,
            "exit_code": None,
            "summary": "queued",
        },
    )
    (job_dir / "stdout.log").write_text("", encoding="utf-8")
    (job_dir / "stderr.log").write_text("", encoding="utf-8")
    return run_id, job_dir, False


def update_status(job_dir: Path, **updates: Any) -> dict[str, Any]:
    status_path = job_dir / "status.json"
    status = read_json(status_path)
    status.update(updates)
    write_json(status_path, status)
    return status


def resolve_repo(root: Path, selector: str | None) -> dict[str, Any]:
    if not selector:
        raise RunnerError("repo_selector is required for this operation")
    repo = lookup_repo(build_repo_index(root), selector)
    return repo.to_dict()


def run_lab_index(root: Path, request: dict[str, Any]) -> OperationResult:
    inputs = request["inputs"]
    records = [record.to_dict() for record in build_repo_index(root)]
    if request.get("repo_selector"):
        repo = lookup_repo(build_repo_index(root), request["repo_selector"])
        records = [repo.to_dict()]
    if isinstance(inputs.get("theme"), str):
        records = [record for record in records if record["theme"] == inputs["theme"]]
    if isinstance(inputs.get("origin_kind"), str):
        records = [record for record in records if record["origin_kind"] == inputs["origin_kind"]]
    return OperationResult(
        result={
            "operation": "lab.index",
            "repo_count": len(records),
            "records": records,
        },
        stdout=json.dumps(records, ensure_ascii=True),
    )


def run_repo_status(root: Path, request: dict[str, Any]) -> OperationResult:
    repo = resolve_repo(root, request.get("repo_selector"))
    repo_path = root / repo["path"]
    completed = subprocess.run(
        ["git", "status", "--short"],
        cwd=repo_path,
        text=True,
        capture_output=True,
        timeout=request["timeout_seconds"],
        check=False,
    )
    rows = [line for line in completed.stdout.splitlines() if line.strip()]
    return OperationResult(
        result={
            "operation": "lab.repo_status",
            "repo": repo,
            "dirty": bool(rows),
            "status_rows": rows,
        },
        stdout=completed.stdout,
        stderr=completed.stderr,
        exit_code=completed.returncode,
    )


def run_smoke_dry_run(root: Path, request: dict[str, Any]) -> OperationResult:
    selector = request.get("repo_selector")
    if not selector:
        raise RunnerError("repo_selector is required for lab.smoke.dry_run")
    record = run_smoke_command(root, selector, dry_run=True)
    return OperationResult(result=record.to_dict(), stdout=record.stdout_log)


def run_evidence_pack(root: Path, request: dict[str, Any]) -> OperationResult:
    selector = request.get("repo_selector")
    if not selector:
        raise RunnerError("repo_selector is required for lab.evidence_pack")
    bundle = build_bundle(root, selector)
    return OperationResult(result=bundle.to_dict(), stdout=bundle.summary_md)


def run_pc4_composition_audit(root: Path, request: dict[str, Any]) -> OperationResult:
    inputs = request["inputs"]
    repo_root = Path(inputs.get("repo_root") or root / DEFAULT_PC4_REPO)
    project_id = inputs.get("project_id") or inputs.get("song_id") or request.get("repo_selector")
    if not isinstance(project_id, str) or not project_id.strip():
        project_id = "nederland/amstel_shock"

    command = [
        sys.executable,
        str(repo_root / "scripts" / "n8n_composition_authority_ops.py"),
        "audit",
        "--repo-root",
        str(repo_root),
        "--project-id",
        project_id,
    ]
    if inputs.get("write_run_record") is True:
        command.append("--write-run-record")

    completed = subprocess.run(
        command,
        cwd=repo_root,
        text=True,
        capture_output=True,
        timeout=request["timeout_seconds"],
        check=False,
    )
    result: Any
    if completed.returncode == 0:
        result = json.loads(completed.stdout)
    else:
        result = {
            "operation": "pc4.composition.audit",
            "project_id": project_id,
            "error": completed.stderr.strip() or completed.stdout.strip(),
        }
    return OperationResult(
        result=result,
        stdout=completed.stdout,
        stderr=completed.stderr,
        exit_code=completed.returncode,
    )


def execute_operation(root: Path, request: dict[str, Any]) -> OperationResult:
    operation = request["operation"]
    if operation == PIPELINE_OPERATION:
        raise RunnerError("mamut.codex_pipeline is handled by the pipeline executor")
    if operation == "lab.index":
        return run_lab_index(root, request)
    if operation == "lab.repo_status":
        return run_repo_status(root, request)
    if operation == "lab.smoke.dry_run":
        return run_smoke_dry_run(root, request)
    if operation == "lab.evidence_pack":
        return run_evidence_pack(root, request)
    if operation == "pc4.composition.audit":
        return run_pc4_composition_audit(root, request)
    raise RunnerError(f"unsupported operation '{operation}'")


def render_result_markdown(run_id: str, request: dict[str, Any], status: dict[str, Any], result: Any) -> str:
    lines = [
        f"# Mamut Lab Runner Job {run_id}",
        "",
        f"- Operation: `{request['operation']}`",
        f"- State: `{status['state']}`",
        f"- Sandbox: `{request['sandbox']}`",
        f"- Repo selector: `{request.get('repo_selector') or ''}`",
        f"- Started: `{status.get('started_at')}`",
        f"- Ended: `{status.get('ended_at')}`",
        "",
        "## Summary",
        "",
    ]
    if isinstance(result, dict):
        summary = result.get("summary")
        if isinstance(summary, dict):
            for key, value in summary.items():
                lines.append(f"- `{key}`: `{value}`")
        elif isinstance(result.get("summary_md"), str):
            lines.append(result["summary_md"])
        elif "repo_count" in result:
            lines.append(f"- Indexed repos: `{result['repo_count']}`")
        elif "dirty" in result:
            lines.append(f"- Dirty: `{result['dirty']}`")
        else:
            lines.append("- Result written to `result.json`.")
    else:
        lines.append("- Result written to `result.json`.")
    return "\n".join(lines) + "\n"


def execute_job(root: Path, run_id: str) -> dict[str, Any]:
    job_dir = run_root(root) / run_id
    request = read_json(job_dir / "input.json")
    update_status(job_dir, state="running", started_at=utc_now(), summary="running")

    try:
        if request["operation"] == PIPELINE_OPERATION:
            status = start_pipeline(root, job_dir, request)
            return status

        operation_result = execute_operation(root, request)
        state = "completed" if operation_result.exit_code == 0 else "failed"
        status = update_status(
            job_dir,
            state=state,
            ended_at=utc_now(),
            exit_code=operation_result.exit_code,
            summary=state,
        )
        (job_dir / "stdout.log").write_text(operation_result.stdout, encoding="utf-8")
        (job_dir / "stderr.log").write_text(operation_result.stderr, encoding="utf-8")
        write_json(job_dir / "result.json", operation_result.result)
        (job_dir / "result.md").write_text(
            render_result_markdown(run_id, request, status, operation_result.result),
            encoding="utf-8",
        )
        write_json(
            job_dir / "artifacts.json",
            {
                "run_dir": str(job_dir),
                "input": str(job_dir / "input.json"),
                "status": str(job_dir / "status.json"),
                "stdout": str(job_dir / "stdout.log"),
                "stderr": str(job_dir / "stderr.log"),
                "result_json": str(job_dir / "result.json"),
                "result_md": str(job_dir / "result.md"),
            },
        )
        return status
    except Exception as exc:
        status = update_status(
            job_dir,
            state="failed",
            ended_at=utc_now(),
            exit_code=1,
            summary=str(exc),
        )
        (job_dir / "stderr.log").write_text(str(exc) + "\n", encoding="utf-8")
        write_json(job_dir / "result.json", {"error": str(exc)})
        (job_dir / "result.md").write_text(
            render_result_markdown(run_id, request, status, {"error": str(exc)}),
            encoding="utf-8",
        )
        return status


def start_job(
    root: Path,
    raw_request: dict[str, Any],
    *,
    async_job: bool = False,
    idempotency_key: str | None = None,
) -> dict[str, Any]:
    run_id, job_dir, existing = create_job(root, raw_request, idempotency_key=idempotency_key)
    if existing:
        return job_status(root, run_id)
    if async_job:
        thread = threading.Thread(target=execute_job, args=(root, run_id), daemon=True)
        thread.start()
        return read_json(job_dir / "status.json")
    return execute_job(root, run_id)


def job_dir_for(root: Path, run_id: str) -> Path:
    candidate = run_root(root) / run_id
    if not candidate.exists():
        raise RunnerError(f"unknown run_id '{run_id}'")
    return candidate


def job_status(root: Path, run_id: str) -> dict[str, Any]:
    job_dir = job_dir_for(root, run_id)
    status = read_json(job_dir / "status.json")
    if status.get("operation") == PIPELINE_OPERATION:
        return pipeline_public_result(job_dir)
    result_path = job_dir / "result.json"
    if result_path.exists():
        status["result"] = read_json(result_path)
    status["artifacts"] = read_json(job_dir / "artifacts.json")
    return status


def tail_logs(root: Path, run_id: str, limit: int = 8000) -> dict[str, str]:
    job_dir = job_dir_for(root, run_id)
    return {
        "stdout": (job_dir / "stdout.log").read_text(encoding="utf-8")[-limit:],
        "stderr": (job_dir / "stderr.log").read_text(encoding="utf-8")[-limit:],
    }


def cancel_job(root: Path, run_id: str) -> dict[str, Any]:
    job_dir = job_dir_for(root, run_id)
    status = read_json(job_dir / "status.json")
    if status["state"] in {"queued", "running", *PIPELINE_STATES}:
        status = update_status(job_dir, state="cancel_requested", summary="cancel requested")
    return status


def approve_job(
    root: Path, run_id: str, payload: dict[str, Any], *, async_job: bool = False
) -> dict[str, Any]:
    job_dir = job_dir_for(root, run_id)
    approvals_path = job_dir / "approvals.json"
    approvals = read_json(approvals_path)
    record = {
        "recorded_at": utc_now(),
        "decision": payload.get("decision", "approve"),
        "approver_label": payload.get("approver_label"),
        "note": payload.get("note"),
        "return_to": payload.get("return_to"),
    }
    approvals.append(record)
    write_json(approvals_path, approvals)

    status = read_json(job_dir / "status.json")
    if status.get("operation") == PIPELINE_OPERATION:
        if async_job:
            def continue_pipeline() -> None:
                try:
                    apply_approval(root, job_dir, record)
                except Exception as exc:
                    update_status(
                        job_dir,
                        state="failed",
                        ended_at=utc_now(),
                        exit_code=1,
                        summary=str(exc),
                    )
                    (job_dir / "stderr.log").write_text(str(exc) + "\n", encoding="utf-8")

            thread = threading.Thread(target=continue_pipeline, daemon=True)
            thread.start()
            return job_status(root, run_id)
        apply_approval(root, job_dir, record)
        return job_status(root, run_id)

    return {"run_id": run_id, "approval": record, "approval_count": len(approvals)}


class RunnerHttpHandler(BaseHTTPRequestHandler):
    server: "RunnerHttpServer"

    def do_POST(self) -> None:
        try:
            self.require_authorized()
            payload = self.read_payload()
            path = urlparse(self.path).path
            if path == "/jobs":
                status = start_job(
                    self.server.lab_root,
                    payload,
                    async_job=True,
                    idempotency_key=self.headers.get("Idempotency-Key"),
                )
                self.write_response(202, status)
                return
            parts = path.strip("/").split("/")
            if len(parts) == 3 and parts[0] == "jobs" and parts[2] == "cancel":
                self.write_response(200, cancel_job(self.server.lab_root, parts[1]))
                return
            if len(parts) == 3 and parts[0] == "jobs" and parts[2] == "approve":
                self.write_response(
                    200, approve_job(self.server.lab_root, parts[1], payload, async_job=True)
                )
                return
            self.write_response(404, {"error": "not found"})
        except Exception as exc:
            self.write_response(400, {"error": str(exc)})

    def do_GET(self) -> None:
        try:
            path = urlparse(self.path).path
            if path != "/healthz":
                self.require_authorized()
            parts = path.strip("/").split("/")
            if len(parts) == 2 and parts[0] == "jobs":
                self.write_response(200, job_status(self.server.lab_root, parts[1]))
                return
            if len(parts) == 3 and parts[0] == "jobs" and parts[2] == "logs":
                self.write_response(200, tail_logs(self.server.lab_root, parts[1]))
                return
            if path == "/healthz":
                self.write_response(200, {"ok": True, "service": "mamut-lab-runner"})
                return
            self.write_response(404, {"error": "not found"})
        except Exception as exc:
            self.write_response(400, {"error": str(exc)})

    def log_message(self, format: str, *args: Any) -> None:
        return

    def read_payload(self) -> dict[str, Any]:
        length = int(self.headers.get("content-length", "0"))
        raw = self.rfile.read(length).decode("utf-8") if length else "{}"
        payload = json.loads(raw or "{}")
        if not isinstance(payload, dict):
            raise RunnerError("request body must be a JSON object")
        return payload

    def require_authorized(self) -> None:
        if not self.server.auth_token:
            return
        header = self.headers.get("Authorization", "")
        prefix = "Bearer "
        supplied = header[len(prefix) :].strip() if header.startswith(prefix) else ""
        if not supplied or supplied != self.server.auth_token:
            raise RunnerError("unauthorized")

    def write_response(self, status_code: int, payload: dict[str, Any]) -> None:
        data = json.dumps(payload, ensure_ascii=True).encode("utf-8")
        self.send_response(status_code)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


class RunnerHttpServer(ThreadingHTTPServer):
    def __init__(
        self, server_address: tuple[str, int], lab_root: Path, auth_token: str | None = None
    ) -> None:
        super().__init__(server_address, RunnerHttpHandler)
        self.lab_root = lab_root
        self.auth_token = auth_token


def serve(root: Path, host: str, port: int, *, auth_token: str | None = None) -> None:
    token = auth_token
    if token is None and host not in {"127.0.0.1", "localhost"}:
        token = load_or_create_runner_token(root)
    resume_pipeline_runs(root)
    server = RunnerHttpServer((host, port), root, token)
    print(f"mamut-lab-runner listening on http://{host}:{port}")
    print(f"run root: {run_root(root)}")
    if token:
        print(f"auth: bearer token required ({runner_token_path(root)})")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("mamut-lab-runner stopped")
    finally:
        server.server_close()


def build_request_from_args(args: argparse.Namespace) -> dict[str, Any]:
    inputs = load_input_payload(args)
    if args.project_id:
        inputs["project_id"] = args.project_id
    if args.repo_root:
        inputs["repo_root"] = args.repo_root
    if args.write_run_record:
        inputs["write_run_record"] = True
    return {
        "operation": args.operation,
        "repo_selector": args.repo,
        "sandbox": args.sandbox,
        "inputs": inputs,
        "timeout_seconds": args.timeout_seconds,
        "approval_policy": "none",
    }


def cli(root: Path | None = None) -> int:
    resolved_root = get_lab_root(root)
    parser = argparse.ArgumentParser(description="Run bounded local Mamut Lab jobs.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    start = subparsers.add_parser("start", help="Start one job and wait for completion.")
    start.add_argument("--operation", required=True)
    start.add_argument("--repo", help="Repo selector for repo-scoped operations.")
    start.add_argument("--sandbox", default="read-only")
    start.add_argument("--input-json", help="Additional inputs as a JSON object.")
    start.add_argument("--input-file", type=Path, help="Additional inputs from a JSON file.")
    start.add_argument("--project-id", help="PC4 project id for pc4.composition.audit.")
    start.add_argument("--repo-root", help="Explicit repo root for operation-specific helpers.")
    start.add_argument("--write-run-record", action="store_true")
    start.add_argument("--timeout-seconds", type=int, default=300)
    start.add_argument("--json", action="store_true")

    status = subparsers.add_parser("status", help="Show job status.")
    status.add_argument("run_id")
    status.add_argument("--json", action="store_true")

    tail = subparsers.add_parser("tail", help="Show job logs.")
    tail.add_argument("run_id")
    tail.add_argument("--json", action="store_true")

    cancel = subparsers.add_parser("cancel", help="Request cancellation.")
    cancel.add_argument("run_id")

    approve = subparsers.add_parser("approve", help="Record an approval decision.")
    approve.add_argument("run_id")
    approve.add_argument("--decision", default="approved")
    approve.add_argument("--approver-label")
    approve.add_argument("--note")
    approve.add_argument("--return-to")

    server = subparsers.add_parser("serve", help="Run the localhost HTTP adapter.")
    server.add_argument("--host", default="127.0.0.1")
    server.add_argument("--port", type=int, default=8765)
    server.add_argument("--auth-token", help="Bearer token required by HTTP clients.")

    args = parser.parse_args()

    try:
        if args.command == "start":
            result = start_job(resolved_root, build_request_from_args(args), async_job=False)
            if args.json:
                print(json.dumps(job_status(resolved_root, result["run_id"]), indent=2))
            else:
                print(f"run_id: {result['run_id']}")
                print(f"state: {result['state']}")
                print(f"summary: {result['summary']}")
            return 0 if result["state"] == "completed" else 1
        if args.command == "status":
            payload = job_status(resolved_root, args.run_id)
            if args.json:
                print(json.dumps(payload, indent=2))
            else:
                print(f"run_id: {payload['run_id']}")
                print(f"state: {payload['state']}")
                print(f"summary: {payload['summary']}")
            return 0
        if args.command == "tail":
            payload = tail_logs(resolved_root, args.run_id)
            if args.json:
                print(json.dumps(payload, indent=2))
            else:
                if payload["stdout"]:
                    print(payload["stdout"].rstrip())
                if payload["stderr"]:
                    print(payload["stderr"].rstrip(), file=sys.stderr)
            return 0
        if args.command == "cancel":
            print(json.dumps(cancel_job(resolved_root, args.run_id), indent=2))
            return 0
        if args.command == "approve":
            print(
                json.dumps(
                    approve_job(
                        resolved_root,
                        args.run_id,
                        {
                            "decision": args.decision,
                            "approver_label": args.approver_label,
                            "note": args.note,
                            "return_to": args.return_to,
                        },
                    ),
                    indent=2,
                )
            )
            return 0
        if args.command == "serve":
            serve(resolved_root, args.host, args.port, auth_token=args.auth_token)
            return 0
    except RunnerError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    return 1
