from __future__ import annotations

import argparse
import json
from pathlib import Path

from .discovery import build_repo_index, get_lab_root, lookup_repo
from .models import EvidenceBundle

SOURCE_PATTERNS = (
    "docs/**/*.md",
    "docs/**/*.thy",
    "bench/**/*",
    "fixtures/**/*",
    "public-fixtures/**/*",
    "patches/**/*",
)
OUTPUT_PATTERNS = (
    "*.log",
    "junit*.xml",
    "coverage*",
    "build/**/*",
    "docs/generated/**/*",
    "**/report.txt",
)


def collect_paths(repo_path: Path, patterns: tuple[str, ...]) -> list[str]:
    result: set[str] = set()
    for pattern in patterns:
        for path in repo_path.glob(pattern):
            if path.is_file():
                result.add(str(path))
    return sorted(result)


def build_bundle(root: Path, selector: str) -> EvidenceBundle:
    index = build_repo_index(root)
    repo = lookup_repo(index, selector)
    repo_path = root / repo.path
    sources = collect_paths(repo_path, SOURCE_PATTERNS)
    outputs = collect_paths(repo_path, OUTPUT_PATTERNS)
    checks = [
        f"readme_present={bool(repo.readme_path)}",
        f"docs_entry_present={bool(repo.docs_entry)}",
        f"smoke_command_present={bool(repo.smoke_command)}",
        f"source_count={len(sources)}",
        f"output_count={len(outputs)}",
    ]
    summary_md = "\n".join(
        [
            f"# Evidence Bundle: {repo.id}",
            "",
            f"- Path: `{repo.path}`",
            f"- Stack: `{repo.primary_stack}`",
            f"- Proof level: `{repo.proof_level or 'unknown'}`",
            f"- Sources: `{len(sources)}`",
            f"- Outputs: `{len(outputs)}`",
        ]
    )
    return EvidenceBundle(
        repo_id=repo.id,
        run_id=f"{repo.id}:bundle",
        sources=sources,
        outputs=outputs,
        checks=checks,
        summary_md=summary_md,
    )


def format_bundle(bundle: EvidenceBundle) -> str:
    lines = [bundle.summary_md, "", "## Checks", *[f"- {check}" for check in bundle.checks], "", "## Sources"]
    lines.extend(f"- {path}" for path in bundle.sources[:40])
    if len(bundle.sources) > 40:
        lines.append(f"- ... ({len(bundle.sources) - 40} more)")
    lines.extend(["", "## Outputs"])
    if bundle.outputs:
        lines.extend(f"- {path}" for path in bundle.outputs[:40])
        if len(bundle.outputs) > 40:
            lines.append(f"- ... ({len(bundle.outputs) - 40} more)")
    else:
        lines.append("- none")
    return "\n".join(lines)


def cli(root: Path | None = None) -> int:
    parser = argparse.ArgumentParser(description="Collect lab evidence sources and outputs.")
    parser.add_argument("--repo", required=True, help="Repo id, pair id, path, or basename.")
    parser.add_argument("--json", action="store_true", help="Emit JSON.")
    args = parser.parse_args()

    bundle = build_bundle(get_lab_root(root), args.repo)
    if args.json:
        print(json.dumps(bundle.to_dict(), indent=2))
    else:
        print(format_bundle(bundle))
    return 0


if __name__ == "__main__":
    raise SystemExit(cli())
