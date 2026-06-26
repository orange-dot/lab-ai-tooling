from __future__ import annotations

import argparse
import json
from pathlib import Path

from .discovery import build_repo_index, get_lab_root, lookup_repo
from .models import DriftFinding

TEXT_LIMIT_BYTES = 512 * 1024
COMPONENT_BUCKETS = ("components", "crates", "services", "cmd", "include", "proto")


def read_text(path: Path) -> str:
    if not path.exists() or not path.is_file() or path.stat().st_size > TEXT_LIMIT_BYTES:
        return ""
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return ""


def collect_component_names(repo_path: Path) -> list[tuple[str, str]]:
    names: list[tuple[str, str]] = []
    for bucket in COMPONENT_BUCKETS:
        bucket_path = repo_path / bucket
        if not bucket_path.exists():
            continue
        for entry in sorted(p for p in bucket_path.iterdir() if p.is_dir()):
            if entry.name.startswith("."):
                continue
            names.append((bucket, entry.name))
    return names


def collect_contract_files(repo_path: Path) -> list[Path]:
    contract_files: list[Path] = []
    for pattern in ("include/**/*.h", "proto/**/*.proto", "spec/**/*", "docs/adrs/*.md"):
        contract_files.extend(path for path in repo_path.glob(pattern) if path.is_file())
    return sorted(set(contract_files))


def audit_repo(root: Path, selector: str) -> list[DriftFinding]:
    index = build_repo_index(root)
    repo = lookup_repo(index, selector)
    repo_path = root / repo.path
    findings: list[DriftFinding] = []

    readme_text = read_text(repo_path / "README.md")
    docs_text = ""
    for candidate in (repo_path / "docs" / "README.md", repo_path / "docs" / "INDEX.md"):
        docs_text += "\n" + read_text(candidate)
    combined = f"{readme_text}\n{docs_text}".lower()

    component_names = collect_component_names(repo_path)
    for bucket, name in component_names:
        variants = {
            name.lower(),
            name.replace("_", " ").lower(),
            name.replace("-", " ").lower(),
            name.replace("_", "-").lower(),
        }
        if name.lower() in {"common", "tests", "test", "internal"}:
            continue
        if not any(len(variant) >= 4 and variant in combined for variant in variants):
            findings.append(
                DriftFinding(
                    repo_id=repo.id,
                    source_type=bucket,
                    target_type="docs",
                    severity="warn",
                    path_a=str((repo_path / bucket / name).relative_to(root)),
                    path_b=repo.readme_path or repo.path,
                    rule_id="component-not-documented",
                    finding=f"'{name}' exists under {bucket}/ but is not mentioned in the main docs entrypoints.",
                )
            )

    contract_files = collect_contract_files(repo_path)
    if contract_files and not combined.strip():
        findings.append(
            DriftFinding(
                repo_id=repo.id,
                source_type="contracts",
                target_type="docs",
                severity="high",
                path_a=str(contract_files[0].relative_to(root)),
                path_b=repo.path,
                rule_id="contracts-without-docs",
                finding="Contract-bearing repo has headers/proto/spec artifacts but no readable README/docs entry text.",
            )
        )

    if contract_files and not repo.smoke_command and repo.primary_stack != "docs":
        findings.append(
            DriftFinding(
                repo_id=repo.id,
                source_type="contracts",
                target_type="smoke",
                severity="warn",
                path_a=str(contract_files[0].relative_to(root)),
                path_b=repo.path,
                rule_id="contract-without-smoke",
                finding="Repo exposes contract-like artifacts but the lab index has no canonical smoke or validation command for it.",
            )
        )

    if (repo_path / "docs" / "adrs").exists() and not repo.docs_entry:
        findings.append(
            DriftFinding(
                repo_id=repo.id,
                source_type="docs/adrs",
                target_type="docs",
                severity="info",
                path_a=str((repo_path / "docs" / "adrs").relative_to(root)),
                path_b=repo.path,
                rule_id="adr-without-entrypoint",
                finding="Repo has ADRs but no docs README/INDEX entrypoint was detected.",
            )
        )
    return findings


def format_findings(findings: list[DriftFinding]) -> str:
    if not findings:
        return "No drift findings."
    lines: list[str] = []
    for finding in findings:
        lines.extend(
            [
                f"[{finding.severity}] {finding.rule_id}",
                f"repo_id: {finding.repo_id}",
                f"source: {finding.path_a}",
                f"target: {finding.path_b}",
                f"finding: {finding.finding}",
                "",
            ]
        )
    return "\n".join(lines).rstrip()


def cli(root: Path | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit contract and docs drift heuristics.")
    parser.add_argument("--repo", required=True, help="Repo id, pair id, path, or basename.")
    parser.add_argument("--json", action="store_true", help="Emit JSON.")
    args = parser.parse_args()

    findings = audit_repo(get_lab_root(root), args.repo)
    if args.json:
        print(json.dumps([finding.to_dict() for finding in findings], indent=2))
    else:
        print(format_findings(findings))
    return 0


if __name__ == "__main__":
    raise SystemExit(cli())
