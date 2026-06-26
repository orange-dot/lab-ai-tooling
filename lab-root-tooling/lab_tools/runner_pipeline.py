from __future__ import annotations

import json
import os
import re
import secrets
import shutil
import subprocess
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml

from .discovery import build_repo_index, lookup_repo

PIPELINE_OPERATION = "mamut.codex_pipeline"
PIPELINE_STATES = {"awaiting-checkpoint", "blocked"}
ACTIVE_PIPELINE_STATES = {"queued", "running", "awaiting-checkpoint", "blocked"}

CAPABILITY_RE = re.compile(r"^(plugin|plugin_skill|skill):([A-Za-z0-9_.-]+)(?::([A-Za-z0-9_.-]+))?$")
PLUGIN_CACHE_VENDOR = "mamut-lab-local"
PLUGIN_CACHE_VERSION = "0.1.0"


class PipelineError(ValueError):
    pass


@dataclass(frozen=True)
class PhaseDefinition:
    name: str
    role: str
    checkpoint: str | None
    artifact_name: str
    default_sandbox: str


PHASES: dict[str, PhaseDefinition] = {
    "plan": PhaseDefinition("plan", "architect", "plan_check", "plan.md", "read-only"),
    "claude_review": PhaseDefinition(
        "claude_review", "reviewer", "review_check", "claude-review.md", "read-only"
    ),
    "plan_refine": PhaseDefinition(
        "plan_refine", "architect", "refine_check", "refined-plan.md", "read-only"
    ),
    "implement": PhaseDefinition(
        "implement", "implementer", None, "implementation-result.md", "workspace-write"
    ),
    "claude_final": PhaseDefinition(
        "claude_final", "reviewer", "final_check", "claude-final-critique.md", "read-only"
    ),
}

PRESET_CAPABILITIES: dict[str, dict[str, list[str]]] = {
    "custom": {name: [] for name in PHASES},
    "modern-c-library": {
        name: ["plugin:modern-c-library"]
        for name in PHASES
    },
    "cpp-core-guidelines": {
        "plan": ["plugin:cpp-core-guidelines"],
        "claude_review": [
            "plugin:cpp-core-guidelines",
            "plugin_skill:cpp-core-guidelines:abstract-reviewer",
        ],
        "plan_refine": ["plugin:cpp-core-guidelines"],
        "implement": ["plugin:cpp-core-guidelines"],
        "claude_final": [
            "plugin:cpp-core-guidelines",
            "plugin_skill:cpp-core-guidelines:abstract-reviewer",
        ],
    },
}

APPROVAL_TRANSITIONS: dict[str, dict[str, str | None]] = {
    "plan_check": {
        "approve": "claude_review",
        "revise": "plan",
        "stop": None,
    },
    "review_check": {
        "approve": "implement",
        "revise": "plan_refine",
        "stop": None,
    },
    "refine_check": {
        "approve": "claude_review",
        "revise": "plan_refine",
        "stop": None,
    },
    "final_check": {
        "approve": None,
        "revise": "implement",
        "stop": None,
    },
}


@dataclass
class PhaseSpec:
    name: str
    role: str
    sandbox: str
    capabilities: list[str]
    checkpoint: str | None
    artifact_name: str


@dataclass
class PipelineSpec:
    target: str
    target_path: str
    idea: str
    preset: str
    dry_run: bool
    enable_workspace_write: bool
    max_cycles: int
    timeout_seconds: int
    codex_home: str
    phases: dict[str, PhaseSpec]

    def to_json(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["phases"] = {name: asdict(phase) for name, phase in self.phases.items()}
        return payload


def utc_now() -> str:
    return datetime.now(UTC).isoformat()


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")


def read_json(path: Path, default: Any = None) -> Any:
    if not path.exists() and default is not None:
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def append_log(path: Path, text: str) -> None:
    if not text:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(text)
        if not text.endswith("\n"):
            handle.write("\n")


def update_status(job_dir: Path, **updates: Any) -> dict[str, Any]:
    status_path = job_dir / "status.json"
    status = read_json(status_path)
    status.update(updates)
    write_json(status_path, status)
    return status


def load_embedded_spec(raw_request: dict[str, Any]) -> dict[str, Any]:
    inputs = raw_request.get("inputs") or {}
    if not isinstance(inputs, dict):
        raise PipelineError("inputs must be a JSON object")

    spec: dict[str, Any] = dict(inputs)
    embedded = spec.pop("spec", None)
    embedded_yaml = spec.pop("spec_yaml", None)
    if embedded is not None and embedded_yaml is not None:
        raise PipelineError("use either inputs.spec or inputs.spec_yaml, not both")
    if isinstance(embedded, str):
        parsed = yaml.safe_load(embedded) if embedded.strip() else {}
        if not isinstance(parsed, dict):
            raise PipelineError("inputs.spec must parse to an object")
        spec.update(parsed)
    elif isinstance(embedded, dict):
        spec.update(embedded)
    elif embedded is not None:
        raise PipelineError("inputs.spec must be an object or YAML/JSON string")
    if embedded_yaml is not None:
        if not isinstance(embedded_yaml, str):
            raise PipelineError("inputs.spec_yaml must be a string")
        parsed = yaml.safe_load(embedded_yaml) if embedded_yaml.strip() else {}
        if not isinstance(parsed, dict):
            raise PipelineError("inputs.spec_yaml must parse to an object")
        spec.update(parsed)

    if raw_request.get("repo_selector") and "target" not in spec:
        spec["target"] = raw_request["repo_selector"]
    if raw_request.get("target") and "target" not in spec:
        spec["target"] = raw_request["target"]
    return spec


def coerce_bool(value: Any, default: bool) -> bool:
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        lowered = value.strip().lower()
        if lowered in {"1", "true", "yes", "on"}:
            return True
        if lowered in {"0", "false", "no", "off"}:
            return False
    raise PipelineError(f"expected boolean, got {value!r}")


def coerce_int(value: Any, default: int, *, minimum: int, maximum: int, field: str) -> int:
    if value is None:
        return default
    if isinstance(value, bool):
        raise PipelineError(f"{field} must be an integer from {minimum} to {maximum}")
    try:
        parsed = int(value)
    except (TypeError, ValueError) as exc:
        raise PipelineError(f"{field} must be an integer from {minimum} to {maximum}") from exc
    if parsed < minimum or parsed > maximum:
        raise PipelineError(f"{field} must be an integer from {minimum} to {maximum}")
    return parsed


def validate_target(root: Path, selector: str) -> tuple[str, str]:
    if not isinstance(selector, str) or not selector.strip():
        raise PipelineError("target is required")
    if Path(selector).is_absolute() or ".." in Path(selector).parts or selector.strip() == ".":
        raise PipelineError("target must be a lab repo selector, not a filesystem path")
    repo = lookup_repo(build_repo_index(root), selector.strip())
    repo_path = root / repo.path
    relative = repo_path.resolve().relative_to(root.resolve())
    if len(relative.parts) < 3 or relative.parts[0] != "workspace":
        raise PipelineError("target must resolve under workspace/<theme>/<repo>")
    return repo.path, str(repo_path)


def normalize_capability(root: Path, value: Any) -> str:
    if not isinstance(value, str) or not value.strip():
        raise PipelineError("capabilities must contain non-empty strings")
    cap = value.strip()
    match = CAPABILITY_RE.match(cap)
    if not match:
        raise PipelineError(f"invalid capability reference {cap!r}")
    kind, name, skill = match.groups()
    if kind in {"plugin", "plugin_skill"}:
        plugin_root = root / "plugins" / name
        if not (plugin_root / ".codex-plugin" / "plugin.json").exists():
            raise PipelineError(f'capability "{cap}" is not available locally')
        if kind == "plugin_skill":
            if not skill:
                raise PipelineError(f"invalid plugin skill capability {cap!r}")
            if not (plugin_root / "skills" / skill / "SKILL.md").exists():
                raise PipelineError(f'capability "{cap}" is not available locally')
    elif kind == "skill":
        if skill is not None:
            raise PipelineError(f"invalid skill capability {cap!r}")
        if not (root / ".agents" / "skills" / name / "SKILL.md").exists():
            raise PipelineError(f'capability "{cap}" is not available locally')
    return cap


def parse_pipeline_spec(root: Path, raw_request: dict[str, Any]) -> PipelineSpec:
    raw = load_embedded_spec(raw_request)
    target_selector = raw.get("target")
    if not isinstance(target_selector, str):
        raise PipelineError("target is required")
    target, target_path = validate_target(root, target_selector)

    idea = raw.get("idea") or raw.get("description")
    if not isinstance(idea, str) or not idea.strip():
        raise PipelineError("idea is required")
    idea = idea.strip()

    preset = raw.get("preset", "custom")
    if not isinstance(preset, str) or preset not in PRESET_CAPABILITIES:
        allowed = ", ".join(sorted(PRESET_CAPABILITIES))
        raise PipelineError(f"preset must be one of: {allowed}")

    dry_run = coerce_bool(raw.get("dry_run"), True)
    enable_workspace_write = coerce_bool(raw.get("enable_workspace_write"), False)

    review = raw.get("review") if isinstance(raw.get("review"), dict) else {}
    max_cycles = coerce_int(
        review.get("max_cycles", raw.get("max_review_cycles")),
        3,
        minimum=1,
        maximum=5,
        field="review.max_cycles",
    )
    timeout_seconds = coerce_int(
        raw.get("timeout_seconds", raw_request.get("timeout_seconds")),
        300,
        minimum=1,
        maximum=7200,
        field="timeout_seconds",
    )

    overrides = raw.get("overrides") if isinstance(raw.get("overrides"), dict) else {}
    phase_overrides = raw.get("phases")
    if phase_overrides is None:
        phase_overrides = overrides.get("phases")
    if phase_overrides is None:
        phase_overrides = {}
    if not isinstance(phase_overrides, dict):
        raise PipelineError("phases must be an object")

    codex_home = raw.get("codex_home") or str(root / "runs" / "mamut-lab-runner" / ".codex-home")
    if not isinstance(codex_home, str) or not codex_home.strip():
        raise PipelineError("codex_home must be a non-empty string")
    codex_home_path = Path(codex_home).expanduser()
    if not codex_home_path.is_absolute():
        codex_home_path = root / codex_home_path
    codex_home = str(codex_home_path)

    phases: dict[str, PhaseSpec] = {}
    for name, definition in PHASES.items():
        override = phase_overrides.get(name, {})
        if override is None:
            override = {}
        if not isinstance(override, dict):
            raise PipelineError(f"phases.{name} must be an object")

        sandbox = override.get("sandbox")
        if sandbox is None:
            if name == "implement" and not enable_workspace_write:
                sandbox = "read-only"
            else:
                sandbox = definition.default_sandbox
        if sandbox not in {"read-only", "workspace-write"}:
            raise PipelineError(f"phases.{name}.sandbox must be read-only or workspace-write")
        if sandbox == "workspace-write" and (dry_run or not enable_workspace_write):
            raise PipelineError("workspace-write requires dry_run=false and enable_workspace_write=true")

        base_caps = list(PRESET_CAPABILITIES[preset][name])
        raw_caps = override.get("capabilities")
        if raw_caps is None:
            caps = base_caps
        else:
            if not isinstance(raw_caps, list):
                raise PipelineError(f"phases.{name}.capabilities must be a list")
            caps = [normalize_capability(root, item) for item in raw_caps]
        extra_caps = override.get("extra_capabilities", [])
        if extra_caps:
            if not isinstance(extra_caps, list):
                raise PipelineError(f"phases.{name}.extra_capabilities must be a list")
            caps.extend(normalize_capability(root, item) for item in extra_caps)
        caps = [normalize_capability(root, item) for item in caps]

        phases[name] = PhaseSpec(
            name=name,
            role=definition.role,
            sandbox=sandbox,
            capabilities=sorted(dict.fromkeys(caps)),
            checkpoint=definition.checkpoint,
            artifact_name=definition.artifact_name,
        )

    return PipelineSpec(
        target=target,
        target_path=target_path,
        idea=idea,
        preset=preset,
        dry_run=dry_run,
        enable_workspace_write=enable_workspace_write,
        max_cycles=max_cycles,
        timeout_seconds=timeout_seconds,
        codex_home=codex_home,
        phases=phases,
    )


def validate_pipeline_start(root: Path, raw_request: dict[str, Any]) -> PipelineSpec:
    return parse_pipeline_spec(root, raw_request)


def active_pipeline_for_target(root: Path, target: str, *, exclude_run_id: str | None = None) -> str | None:
    runs_dir = root / "runs" / "mamut-lab-runner"
    if not runs_dir.exists():
        return None
    for status_path in runs_dir.glob("*/status.json"):
        run_id = status_path.parent.name
        if exclude_run_id and run_id == exclude_run_id:
            continue
        try:
            status = read_json(status_path)
        except Exception:
            continue
        if status.get("operation") != PIPELINE_OPERATION:
            continue
        if status.get("state") not in ACTIVE_PIPELINE_STATES:
            continue
        pipeline_path = status_path.parent / "pipeline.json"
        candidate_target = None
        if not pipeline_path.exists():
            input_path = status_path.parent / "input.json"
            if input_path.exists():
                try:
                    candidate_target = load_embedded_spec(read_json(input_path)).get("target")
                except Exception:
                    candidate_target = None
        else:
            try:
                pipeline = read_json(pipeline_path)
                candidate_target = pipeline.get("spec", {}).get("target")
            except Exception:
                candidate_target = None
        if candidate_target == target:
            return run_id
    return None


def stage_capabilities(root: Path, spec: PipelineSpec) -> list[dict[str, str]]:
    staged: list[dict[str, str]] = []
    codex_home = Path(spec.codex_home)
    for phase in spec.phases.values():
        for cap in phase.capabilities:
            match = CAPABILITY_RE.match(cap)
            if not match:
                raise PipelineError(f"invalid capability reference {cap!r}")
            kind, name, skill = match.groups()
            if kind in {"plugin", "plugin_skill"}:
                source = root / "plugins" / name
                destination = (
                    codex_home
                    / "plugins"
                    / "cache"
                    / PLUGIN_CACHE_VENDOR
                    / name
                    / PLUGIN_CACHE_VERSION
                )
                shutil.copytree(source, destination, dirs_exist_ok=True)
                staged.append({"capability": cap, "source": str(source), "destination": str(destination)})
                if kind == "plugin_skill" and skill:
                    skill_path = destination / "skills" / skill / "SKILL.md"
                    if not skill_path.exists():
                        raise PipelineError(f'capability "{cap}" failed staging')
            elif kind == "skill":
                source = root / ".agents" / "skills" / name
                destination = codex_home / "skills" / name
                shutil.copytree(source, destination, dirs_exist_ok=True)
                staged.append({"capability": cap, "source": str(source), "destination": str(destination)})
    return staged


def runner_asset(root: Path, *parts: str) -> Path:
    return root / "plugins" / "mamut-lab-runner" / Path(*parts)


def ensure_runner_assets(root: Path) -> dict[str, str]:
    assets = {
        "pipeline_flow": runner_asset(root, "flows", "mamut_codex_pipeline.yaml"),
        "profile": runner_asset(root, "profiles", "mamut_codex.yaml"),
        "policy": runner_asset(root, "project-policies", "mamut_codex.yaml"),
    }
    missing = [str(path) for path in assets.values() if not path.exists()]
    if missing:
        raise PipelineError("missing runner cooperations assets: " + ", ".join(missing))
    return {name: str(path) for name, path in assets.items()}


def phase_flow_path(job_dir: Path, phase: PhaseSpec) -> Path:
    flow_dir = job_dir / "cooperations-flows"
    flow_dir.mkdir(parents=True, exist_ok=True)
    path = flow_dir / f"{phase.name}.yaml"
    content = f"""version: 1
flow:
  id: mamut_codex_{phase.name}
  name: Mamut Codex {phase.name}
  start_at: run_phase
  states:
    run_phase:
      type: agent
      role: {phase.role}
      next: report
    report:
      type: report
      artifact: final_report
      sections:
        - title: Phase Output
          ref: state.run_phase.content
      next: done
    done:
      type: succeed
"""
    path.write_text(content, encoding="utf-8")
    return path


def pipeline_state_path(job_dir: Path) -> Path:
    return job_dir / "pipeline.json"


def phases_manifest_path(job_dir: Path) -> Path:
    return job_dir / "phases.json"


def load_pipeline_state(job_dir: Path) -> dict[str, Any]:
    return read_json(pipeline_state_path(job_dir))


def save_pipeline_state(job_dir: Path, state: dict[str, Any]) -> None:
    state["updated_at"] = utc_now()
    write_json(pipeline_state_path(job_dir), state)


def load_phase_manifest(job_dir: Path) -> dict[str, Any]:
    return read_json(phases_manifest_path(job_dir), {"phases": [], "updated_at": utc_now()})


def append_phase_record(job_dir: Path, record: dict[str, Any]) -> None:
    manifest = load_phase_manifest(job_dir)
    manifest.setdefault("phases", []).append(record)
    manifest["updated_at"] = utc_now()
    write_json(phases_manifest_path(job_dir), manifest)


def artifacts_manifest(job_dir: Path) -> dict[str, Any]:
    artifacts_dir = job_dir / "artifacts"
    result: dict[str, Any] = {
        "run_dir": str(job_dir),
        "input": str(job_dir / "input.json"),
        "status": str(job_dir / "status.json"),
        "stdout": str(job_dir / "stdout.log"),
        "stderr": str(job_dir / "stderr.log"),
        "phases": str(phases_manifest_path(job_dir)),
        "pipeline": str(pipeline_state_path(job_dir)),
        "artifacts_dir": str(artifacts_dir),
        "files": {},
    }
    if artifacts_dir.exists():
        for path in sorted(artifacts_dir.glob("*.md")):
            result["files"][path.stem] = str(path)
    return result


def write_artifacts_manifest(job_dir: Path) -> dict[str, Any]:
    manifest = artifacts_manifest(job_dir)
    write_json(job_dir / "artifacts.json", manifest)
    return manifest


def status_payload(job_dir: Path) -> dict[str, Any]:
    status = read_json(job_dir / "status.json")
    if pipeline_state_path(job_dir).exists():
        pipeline = read_json(pipeline_state_path(job_dir))
        status["phase"] = pipeline.get("current_checkpoint") or pipeline.get("next_phase")
        status["cycles_remaining"] = max(
            0,
            int(pipeline.get("spec", {}).get("max_cycles", 3))
            - int(pipeline.get("review_cycles_used", 0)),
        )
    if phases_manifest_path(job_dir).exists():
        status["phases"] = read_json(phases_manifest_path(job_dir)).get("phases", [])
    approvals_path = job_dir / "approvals.json"
    if approvals_path.exists():
        status["decisions"] = read_json(approvals_path)
    status["artifacts"] = write_artifacts_manifest(job_dir)
    return status


def initialize_pipeline(root: Path, job_dir: Path, request: dict[str, Any]) -> PipelineSpec:
    spec = parse_pipeline_spec(root, request)
    busy = active_pipeline_for_target(root, spec.target, exclude_run_id=job_dir.name)
    if busy:
        raise PipelineError(f"target {spec.target!r} already has active pipeline {busy}")

    staged = stage_capabilities(root, spec)
    ensure_runner_assets(root)
    artifacts_dir = job_dir / "artifacts"
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    (artifacts_dir / "idea.md").write_text(spec.idea + "\n", encoding="utf-8")
    write_json(
        job_dir / "staged-capabilities.json",
        {"codex_home": spec.codex_home, "staged": staged, "updated_at": utc_now()},
    )
    state = {
        "spec": spec.to_json(),
        "next_phase": "plan",
        "current_checkpoint": None,
        "review_cycles_used": 0,
        "created_at": utc_now(),
        "updated_at": utc_now(),
    }
    save_pipeline_state(job_dir, state)
    write_json(phases_manifest_path(job_dir), {"phases": [], "updated_at": utc_now()})
    write_artifacts_manifest(job_dir)
    return spec


def spec_from_state(state: dict[str, Any]) -> PipelineSpec:
    raw = state["spec"]
    phases = {
        name: PhaseSpec(**phase_payload)
        for name, phase_payload in raw.get("phases", {}).items()
    }
    return PipelineSpec(
        target=raw["target"],
        target_path=raw["target_path"],
        idea=raw["idea"],
        preset=raw["preset"],
        dry_run=raw["dry_run"],
        enable_workspace_write=raw["enable_workspace_write"],
        max_cycles=int(raw["max_cycles"]),
        timeout_seconds=int(raw["timeout_seconds"]),
        codex_home=raw["codex_home"],
        phases=phases,
    )


def resolve_coop_command(root: Path, dry_run: bool) -> tuple[list[str], Path | None]:
    env_path = os.environ.get("COOP_CLI_PATH")
    if env_path:
        return [env_path], None
    binary = root / "workspace" / "platform" / "cooperations" / "coop"
    if binary.exists():
        return [str(binary)], None
    coop_root = root / "workspace" / "platform" / "cooperations"
    if dry_run:
        return ["go", "-C", str(coop_root), "run", "./cmd/coop"], None
    raise PipelineError(
        "COOP_CLI_PATH is required for real pipeline phases; build workspace/platform/cooperations/coop first"
    )


def phase_prompt(spec: PipelineSpec, phase_name: str, job_dir: Path) -> str:
    artifacts_dir = job_dir / "artifacts"

    def read_artifact(name: str) -> str:
        path = artifacts_dir / name
        return path.read_text(encoding="utf-8") if path.exists() else ""

    if phase_name == "plan":
        return (
            "Create a Mamut Lab implementation plan for this idea. Include architecture, hard "
            "requirements, risks, acceptance criteria, selected plugin/skill assumptions, and a "
            "checkpoint-ready implementation sequence.\n\nIdea:\n"
            + spec.idea
        )
    if phase_name == "claude_review":
        plan = read_artifact("refined-plan.md") or read_artifact("plan.md")
        return (
            "Review this Mamut Lab Codex plan as a strict reviewer and critic. Focus on boundary "
            "errors, missing tests, unsafe assumptions, plugin/skill selection, and implementation "
            "risks. Return concrete findings and required amendments.\n\nIdea:\n"
            + spec.idea
            + "\n\nPlan:\n"
            + plan
        )
    if phase_name == "plan_refine":
        return (
            "Refine the Mamut Lab Codex plan using the reviewer critique. Preserve the user's "
            "workflow intent, resolve critical findings, and produce the next approval-ready plan.\n\n"
            "Idea:\n"
            + spec.idea
            + "\n\nCurrent plan:\n"
            + read_artifact("plan.md")
            + "\n\nReviewer critique:\n"
            + read_artifact("claude-review.md")
        )
    if phase_name == "implement":
        return (
            "Implement the approved Mamut Lab plan in the target repository. Use the activated "
            "plugins and skills. Keep changes scoped, preserve user work, and report changed files "
            "and validation results.\n\nIdea:\n"
            + spec.idea
            + "\n\nApproved plan:\n"
            + (read_artifact("refined-plan.md") or read_artifact("plan.md"))
        )
    if phase_name == "claude_final":
        return (
            "Perform a final acceptance critique of the implementation result. Focus on behavioral "
            "risk, missing tests, unsafe writes, and whether the implementation matches the approved "
            "plan.\n\nIdea:\n"
            + spec.idea
            + "\n\nPlan:\n"
            + (read_artifact("refined-plan.md") or read_artifact("plan.md"))
            + "\n\nImplementation result:\n"
            + read_artifact("implementation-result.md")
        )
    raise PipelineError(f"unknown phase {phase_name!r}")


def parse_task_id(stdout: str) -> str | None:
    match = re.search(r"Task\s+([A-Za-z0-9_.:-]+)\s+(?:completed|failed)", stdout)
    return match.group(1) if match else None


def read_generated_artifact(job_dir: Path, task_id: str | None, phase: PhaseSpec) -> str | None:
    if not task_id:
        return None
    task_dir = job_dir / "cooperations-generated" / task_id
    candidates: list[Path]
    if phase.role == "architect":
        candidates = [task_dir / "design.md", task_dir / "README.md"]
    elif phase.role == "reviewer":
        candidates = [task_dir / "review.md", task_dir / "README.md"]
    else:
        candidates = [task_dir / "README.md"]
        code_dir = task_dir / "code"
        if code_dir.exists():
            candidates.extend(sorted(path for path in code_dir.rglob("*") if path.is_file()))
    for candidate in candidates:
        if candidate.exists() and candidate.is_file():
            return candidate.read_text(encoding="utf-8", errors="replace")
    return None


def render_phase_artifact(
    spec: PipelineSpec,
    phase: PhaseSpec,
    prompt: str,
    completed: subprocess.CompletedProcess[str],
    task_id: str | None,
) -> str:
    title = phase.name.replace("_", " ").title()
    mode = "dry-run" if spec.dry_run else "real"
    lines = [
        f"# {title}",
        "",
        f"- Mode: `{mode}`",
        f"- Role: `{phase.role}`",
        f"- Sandbox: `{phase.sandbox}`",
        f"- Task ID: `{task_id or ''}`",
        f"- Capabilities: `{', '.join(phase.capabilities) if phase.capabilities else 'none'}`",
        "",
        "## Prompt",
        "",
        prompt,
        "",
        "## Cooperations Stdout",
        "",
        "```text",
        completed.stdout.strip(),
        "```",
    ]
    if completed.stderr.strip():
        lines.extend(["", "## Cooperations Stderr", "", "```text", completed.stderr.strip(), "```"])
    return "\n".join(lines).rstrip() + "\n"


def run_coop_phase(root: Path, job_dir: Path, spec: PipelineSpec, phase_name: str) -> dict[str, Any]:
    phase = spec.phases[phase_name]
    if phase.sandbox == "workspace-write" and (spec.dry_run or not spec.enable_workspace_write):
        raise PipelineError("workspace-write phase reached without explicit enable_workspace_write")

    assets = ensure_runner_assets(root)
    prompt = phase_prompt(spec, phase_name, job_dir)
    task_file = job_dir / "tasks" / f"{phase.name}.json"
    task_file.parent.mkdir(parents=True, exist_ok=True)
    write_json(
        task_file,
        {
            "description": prompt,
            "sandbox": phase.sandbox,
            "capabilities": phase.capabilities,
            "flow": str(phase_flow_path(job_dir, phase)),
            "profile": assets["profile"],
            "policy": assets["policy"],
        },
    )

    command, _ = resolve_coop_command(root, spec.dry_run)
    command = [
        *command,
        "run",
        "--workflow",
        str(phase_flow_path(job_dir, phase)),
        "--profile",
        assets["profile"],
        "--policy",
        assets["policy"],
        "--sandbox",
        phase.sandbox,
        "--max-cycles",
        str(spec.max_cycles),
        "--task-file",
        str(task_file),
    ]
    if spec.dry_run:
        command.append("--dry-run")
    for capability in phase.capabilities:
        command.extend(["--capability", capability])

    env = os.environ.copy()
    env["CODEX_HOME"] = spec.codex_home
    env["COOPERATIONS_DIR"] = str(job_dir / ".cooperations")
    env["COOPERATIONS_GENERATED_DIR"] = str(job_dir / "cooperations-generated")
    env["MAX_REVIEW_CYCLES"] = str(spec.max_cycles)

    started_at = utc_now()
    update_status(job_dir, state="running", phase=phase.name, summary=f"running {phase.name}")
    completed = subprocess.run(
        command,
        cwd=spec.target_path,
        text=True,
        capture_output=True,
        timeout=spec.timeout_seconds,
        check=False,
        env=env,
    )
    append_log(job_dir / "stdout.log", completed.stdout)
    append_log(job_dir / "stderr.log", completed.stderr)
    task_id = parse_task_id(completed.stdout)

    artifact_content = read_generated_artifact(job_dir, task_id, phase)
    if artifact_content is None:
        artifact_content = render_phase_artifact(spec, phase, prompt, completed, task_id)

    artifacts_dir = job_dir / "artifacts"
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    artifact_path = artifacts_dir / phase.artifact_name
    artifact_path.write_text(artifact_content, encoding="utf-8")

    record = {
        "name": phase.name,
        "role": phase.role,
        "sandbox": phase.sandbox,
        "capabilities": phase.capabilities,
        "checkpoint": phase.checkpoint,
        "task_id": task_id,
        "state": "completed" if completed.returncode == 0 else "failed",
        "artifact": str(artifact_path),
        "started_at": started_at,
        "ended_at": utc_now(),
        "exit_code": completed.returncode,
        "command": command,
    }
    append_phase_record(job_dir, record)
    write_artifacts_manifest(job_dir)
    if completed.returncode != 0:
        raise PipelineError(f"phase {phase.name} failed with exit code {completed.returncode}")
    return record


def advance_pipeline(root: Path, job_dir: Path) -> dict[str, Any]:
    state = load_pipeline_state(job_dir)
    spec = spec_from_state(state)

    while True:
        next_phase = state.get("next_phase")
        if next_phase is None:
            status = update_status(
                job_dir,
                state="completed",
                ended_at=utc_now(),
                exit_code=0,
                phase=None,
                summary="pipeline completed",
            )
            write_result_files(job_dir)
            return status
        if next_phase not in PHASES:
            raise PipelineError(f"unknown next pipeline phase {next_phase!r}")

        phase_record = run_coop_phase(root, job_dir, spec, next_phase)
        phase = spec.phases[next_phase]
        state = load_pipeline_state(job_dir)
        if next_phase == "claude_review":
            state["review_cycles_used"] = int(state.get("review_cycles_used", 0)) + 1

        if phase.checkpoint:
            state["current_checkpoint"] = phase.checkpoint
            state["next_phase"] = None
            save_pipeline_state(job_dir, state)
            status = update_status(
                job_dir,
                state="awaiting-checkpoint",
                phase=phase.checkpoint,
                summary=f"awaiting {phase.checkpoint}",
                exit_code=None,
            )
            write_result_files(job_dir)
            return status

        if next_phase == "implement":
            state["next_phase"] = "claude_final"
        elif next_phase == "claude_final":
            state["current_checkpoint"] = "final_check"
            state["next_phase"] = None
            save_pipeline_state(job_dir, state)
            status = update_status(
                job_dir,
                state="awaiting-checkpoint",
                phase="final_check",
                summary="awaiting final_check",
                exit_code=None,
            )
            write_result_files(job_dir)
            return status
        else:
            state["next_phase"] = phase_record.get("next_phase")
        save_pipeline_state(job_dir, state)


def start_pipeline(root: Path, job_dir: Path, request: dict[str, Any]) -> dict[str, Any]:
    initialize_pipeline(root, job_dir, request)
    return advance_pipeline(root, job_dir)


def normalize_decision(raw: Any) -> str:
    if not isinstance(raw, str):
        raise PipelineError("decision is required")
    decision = raw.strip().lower()
    aliases = {
        "approved": "approve",
        "approve": "approve",
        "revise": "revise",
        "return-to-step": "revise",
        "changes_requested": "revise",
        "stop": "stop",
        "reject": "stop",
        "rejected": "stop",
    }
    if decision not in aliases:
        raise PipelineError("decision must be approve, revise, or stop")
    return aliases[decision]


def apply_approval(root: Path, job_dir: Path, approval: dict[str, Any]) -> dict[str, Any]:
    status = read_json(job_dir / "status.json")
    if status.get("operation") != PIPELINE_OPERATION:
        return status
    if status.get("state") != "awaiting-checkpoint":
        raise PipelineError("pipeline is not awaiting a checkpoint")

    state = load_pipeline_state(job_dir)
    checkpoint = state.get("current_checkpoint")
    if checkpoint not in APPROVAL_TRANSITIONS:
        raise PipelineError(f"unknown checkpoint {checkpoint!r}")

    decision = normalize_decision(approval.get("decision"))
    if decision == "stop":
        state["current_checkpoint"] = None
        state["next_phase"] = None
        save_pipeline_state(job_dir, state)
        status = update_status(
            job_dir,
            state="failed",
            ended_at=utc_now(),
            exit_code=1,
            phase=checkpoint,
            summary=f"pipeline stopped at {checkpoint}",
        )
        write_result_files(job_dir)
        return status

    spec = spec_from_state(state)
    if checkpoint == "review_check" and decision == "revise":
        remaining = spec.max_cycles - int(state.get("review_cycles_used", 0))
        if remaining <= 0:
            raise PipelineError("review cycles exhausted; approve or stop")

    next_phase = APPROVAL_TRANSITIONS[checkpoint][decision]
    if checkpoint == "refine_check" and decision == "approve":
        remaining = spec.max_cycles - int(state.get("review_cycles_used", 0))
        next_phase = "claude_review" if remaining > 0 else "implement"

    state["current_checkpoint"] = None
    state["next_phase"] = next_phase
    save_pipeline_state(job_dir, state)
    if next_phase is None:
        status = update_status(
            job_dir,
            state="completed",
            ended_at=utc_now(),
            exit_code=0,
            phase=None,
            summary="pipeline approved",
        )
        write_result_files(job_dir)
        return status
    return advance_pipeline(root, job_dir)


def write_result_files(job_dir: Path) -> None:
    payload = status_payload(job_dir)
    write_json(job_dir / "result.json", payload)
    lines = [
        f"# Mamut Codex Pipeline {job_dir.name}",
        "",
        f"- State: `{payload.get('state')}`",
        f"- Phase: `{payload.get('phase') or ''}`",
        f"- Summary: `{payload.get('summary')}`",
        f"- Cycles remaining: `{payload.get('cycles_remaining', '')}`",
        "",
        "## Artifacts",
        "",
    ]
    files = payload.get("artifacts", {}).get("files", {})
    if files:
        for name, path in sorted(files.items()):
            lines.append(f"- `{name}`: `{path}`")
    else:
        lines.append("- No artifacts yet.")
    (job_dir / "result.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def resume_pipeline_runs(root: Path) -> list[dict[str, Any]]:
    runs_dir = root / "runs" / "mamut-lab-runner"
    resumed: list[dict[str, Any]] = []
    if not runs_dir.exists():
        return resumed
    for status_path in runs_dir.glob("*/status.json"):
        job_dir = status_path.parent
        try:
            status = read_json(status_path)
        except Exception:
            continue
        if status.get("operation") != PIPELINE_OPERATION:
            continue
        state = status.get("state")
        if state == "awaiting-checkpoint":
            resumed.append({"run_id": job_dir.name, "state": state, "phase": status.get("phase")})
            continue
        if state in {"queued", "running"}:
            update_status(
                job_dir,
                state="blocked",
                ended_at=utc_now(),
                exit_code=1,
                summary="runner restarted during active pipeline phase",
            )
            write_result_files(job_dir)
            resumed.append({"run_id": job_dir.name, "state": "blocked", "phase": status.get("phase")})
    return resumed


def runner_token_path(root: Path) -> Path:
    return root / "runs" / "mamut-lab-runner" / ".runner-token"


def load_or_create_runner_token(root: Path) -> str:
    path = runner_token_path(root)
    if path.exists():
        return path.read_text(encoding="utf-8").strip()
    path.parent.mkdir(parents=True, exist_ok=True)
    token = secrets.token_urlsafe(32)
    path.write_text(token + "\n", encoding="utf-8")
    try:
        path.chmod(0o600)
    except OSError:
        pass
    return token


def validate_token(root: Path, supplied: str | None) -> bool:
    expected_path = runner_token_path(root)
    if not expected_path.exists():
        return False
    expected = expected_path.read_text(encoding="utf-8").strip()
    return bool(supplied and secrets.compare_digest(supplied, expected))


def pipeline_public_result(job_dir: Path) -> dict[str, Any]:
    return status_payload(job_dir)
