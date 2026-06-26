from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from .discovery import build_pair_map, build_repo_index, get_lab_root
from .models import SnapshotDiffRecord

TEXT_DOC_SUFFIXES = {".md", ".txt", ".rst", ".pdf"}
CONTRACT_MARKERS = {"include", "proto", "spec", "docs/adrs", "docs/architecture", "docs/authority"}


def file_digest(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_file_map(repo_path: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    for path in sorted(repo_path.rglob("*")):
        if not path.is_file():
            continue
        relative = str(path.relative_to(repo_path))
        result[relative] = file_digest(path)
    return result


def classify_doc_only(paths: list[str]) -> bool:
    if not paths:
        return True
    return all(
        Path(path).suffix.lower() in TEXT_DOC_SUFFIXES
        or path.startswith("docs/")
        or path.endswith("README.md")
        for path in paths
    )


def classify_contract_hits(paths: list[str]) -> list[str]:
    hits: list[str] = []
    for path in paths:
        lower = path.lower()
        if any(marker in lower for marker in CONTRACT_MARKERS) or Path(path).suffix in {
            ".h",
            ".proto",
            ".toml",
            ".yaml",
            ".yml",
            ".json",
        }:
            hits.append(path)
    return hits


def diff_pair(root: Path, pair_id: str) -> SnapshotDiffRecord:
    pairs = build_pair_map(build_repo_index(root))
    pair = pairs.get(pair_id)
    if not pair or "fork" not in pair or "workspace" not in pair:
        raise KeyError(f"Pair '{pair_id}' does not have both fork and workspace sides.")

    fork = pair["fork"]
    workspace = pair["workspace"]
    fork_map = build_file_map(root / fork.path)
    workspace_map = build_file_map(root / workspace.path)

    changed: list[str] = []
    for rel in sorted(set(fork_map) | set(workspace_map)):
        if fork_map.get(rel) != workspace_map.get(rel):
            changed.append(rel)

    added = len([path for path in changed if path not in fork_map])
    removed = len([path for path in changed if path not in workspace_map])
    modified = len(changed) - added - removed
    summary = f"{pair_id}: {modified} modified, {added} added, {removed} removed"
    return SnapshotDiffRecord(
        pair_id=pair_id,
        fork_path=fork.path,
        workspace_path=workspace.path,
        changed_files=changed,
        doc_only=classify_doc_only(changed),
        contract_hits=classify_contract_hits(changed),
        summary=summary,
    )


def format_record(record: SnapshotDiffRecord) -> str:
    lines = [
        f"pair_id: {record.pair_id}",
        f"fork_path: {record.fork_path}",
        f"workspace_path: {record.workspace_path}",
        f"doc_only: {record.doc_only}",
        f"summary: {record.summary}",
        "changed_files:",
    ]
    if record.changed_files:
        lines.extend(f"- {path}" for path in record.changed_files[:40])
        if len(record.changed_files) > 40:
            lines.append(f"- ... ({len(record.changed_files) - 40} more)")
    else:
        lines.append("- none")
    lines.append("contract_hits:")
    if record.contract_hits:
        lines.extend(f"- {path}" for path in record.contract_hits[:20])
    else:
        lines.append("- none")
    return "\n".join(lines)


def cli(root: Path | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Compare extracted fork/workspace snapshot pairs when both sides exist."
    )
    parser.add_argument("--pair", required=True, help="Pair id, for example mamut-sint-sw.")
    parser.add_argument("--json", action="store_true", help="Emit JSON.")
    args = parser.parse_args()

    record = diff_pair(get_lab_root(root), args.pair)
    if args.json:
        print(json.dumps(record.to_dict(), indent=2))
    else:
        print(format_record(record))
    return 0


if __name__ == "__main__":
    raise SystemExit(cli())
