from __future__ import annotations

import argparse
import json
import subprocess
from datetime import UTC, datetime
from pathlib import Path

from .discovery import build_repo_index, get_lab_root, lookup_repo
from .models import SmokeRunRecord

ARTIFACT_GLOBS = (
    "coverage*",
    "junit*.xml",
    "*.log",
    "build/report.txt",
    "docs/generated/*",
)


def detect_artifacts(repo_path: Path) -> list[str]:
    artifacts: set[str] = set()
    for pattern in ARTIFACT_GLOBS:
        for path in repo_path.glob(pattern):
            if path.is_file():
                artifacts.add(str(path))
    return sorted(artifacts)


def run_smoke_command(root: Path, selector: str, dry_run: bool = False) -> SmokeRunRecord:
    index = build_repo_index(root)
    repo = lookup_repo(index, selector)
    if not repo.smoke_command:
        raise ValueError(f"Repo '{repo.id}' has no known smoke command.")

    repo_path = root / repo.path
    started = datetime.now(UTC)
    if dry_run:
        return SmokeRunRecord(
            repo_id=repo.id,
            command_id=f"{repo.id}:smoke",
            cwd=str(repo_path),
            started_at=started.isoformat(),
            ended_at=started.isoformat(),
            exit_code=0,
            proof_level=repo.proof_level or "smoke",
            artifacts=detect_artifacts(repo_path),
            stdout_log=repo.smoke_command,
            stderr_log="",
        )

    completed = subprocess.run(
        repo.smoke_command,
        cwd=repo_path,
        shell=True,
        text=True,
        capture_output=True,
    )
    ended = datetime.now(UTC)
    return SmokeRunRecord(
        repo_id=repo.id,
        command_id=f"{repo.id}:smoke",
        cwd=str(repo_path),
        started_at=started.isoformat(),
        ended_at=ended.isoformat(),
        exit_code=completed.returncode,
        proof_level=repo.proof_level or "smoke",
        artifacts=detect_artifacts(repo_path),
        stdout_log=completed.stdout,
        stderr_log=completed.stderr,
    )


def format_run(run: SmokeRunRecord) -> str:
    lines = [
        f"repo_id: {run.repo_id}",
        f"command_id: {run.command_id}",
        f"cwd: {run.cwd}",
        f"proof_level: {run.proof_level}",
        f"exit_code: {run.exit_code}",
        f"started_at: {run.started_at}",
        f"ended_at: {run.ended_at}",
        "artifacts:",
    ]
    if run.artifacts:
        lines.extend(f"- {artifact}" for artifact in run.artifacts)
    else:
        lines.append("- none")
    if run.stdout_log:
        lines.extend(["stdout:", run.stdout_log.rstrip()])
    if run.stderr_log:
        lines.extend(["stderr:", run.stderr_log.rstrip()])
    return "\n".join(lines)


def cli(root: Path | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run or inspect canonical smoke commands.")
    parser.add_argument("--repo", required=True, help="Repo id, pair id, path, or basename.")
    parser.add_argument("--json", action="store_true", help="Emit JSON.")
    parser.add_argument("--dry-run", action="store_true", help="Do not execute; print the selected command.")
    args = parser.parse_args()

    resolved_root = get_lab_root(root)
    run = run_smoke_command(resolved_root, args.repo, dry_run=args.dry_run)
    if args.json:
        print(json.dumps(run.to_dict(), indent=2))
    else:
        print(format_run(run))
    return 0 if run.exit_code == 0 else run.exit_code


if __name__ == "__main__":
    raise SystemExit(cli())
