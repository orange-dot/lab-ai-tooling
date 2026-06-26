from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from .models import RepoRecord

TOP_LEVELS = ("workspace",)
THEMES = {"systems", "platform", "obsidian", "research", "product"}
AGENT_DOCS = ("AGENTS.md", "CLAUDE.md", "DEVELOPMENT.md", "PLAN-hard-specs.md")
STACK_MARKERS = {
    "rust": ("Cargo.toml", "Cargo.lock", "rust-toolchain.toml"),
    "typescript": ("package.json", "tsconfig.json", "manifest.json", "esbuild.config.mjs"),
    "go": ("go.mod",),
    "c": ("CMakeLists.txt", "Makefile"),
}
SMOKE_RULES = {
    "cooperations": ("go build -o coop ./cmd/coop", "smoke"),
    "ekk-runtime": (
        "cmake -S . -B build && cmake --build build && ctest --test-dir build --output-on-failure",
        "smoke",
    ),
    "mamut-sint-sw-remote-up-21-4": ("cargo test --locked", "smoke"),
    "mamut-music-os-remote-up-21-4": ("make validate", "validation"),
    "mamut-diverter-remote-up-21-4": ("make test", "smoke"),
    "mamit-sint-hw-remote-up-21-4": ("cargo test --locked", "smoke"),
    "pc4-microkit-studio": ("bash scripts/smoke.sh", "smoke"),
    "wmidi": ("cargo test", "smoke"),
}
DOCS_ONLY_REPOS = {
    "mamut-platform-remote-up-21-4",
}


def get_lab_root(start: Path | None = None) -> Path:
    current = (start or Path.cwd()).resolve()
    for candidate in [current, *current.parents]:
        if (candidate / "LAB_LAYOUT.md").exists() and (candidate / "plugins").exists():
            return candidate
        if all((candidate / top).exists() for top in ("archives", "workspace")):
            return candidate
    raise FileNotFoundError("Could not find lab root from current path.")


def derive_pair_id(repo_name: str) -> str:
    pair_id = re.sub(r"-remote-up-\d+(?:-\d+)*$", "", repo_name)
    pair_id = re.sub(r"-(main|master)$", "", pair_id)
    return pair_id


def detect_stack(repo_path: Path) -> str:
    hits: list[str] = []
    for stack, markers in STACK_MARKERS.items():
        found = any((repo_path / marker).exists() for marker in markers)
        if not found:
            found = any(any(True for _ in repo_path.rglob(marker)) for marker in markers)
        if found:
            hits.append(stack)
    if "c" not in hits:
        has_c_sources = any(True for _ in repo_path.rglob("*.c")) or any(
            True for _ in repo_path.rglob("*.h")
        )
        if has_c_sources:
            hits.append("c")
    if not hits:
        has_docs = (repo_path / "docs").exists() or (repo_path / "README.md").exists()
        return "docs" if has_docs else "unknown"
    if len(hits) == 1:
        return hits[0]
    return "+".join(sorted(set(hits)))


def detect_docs_entry(repo_path: Path, root: Path) -> str | None:
    candidates = [
        repo_path / "docs" / "README.md",
        repo_path / "docs" / "INDEX.md",
        repo_path / "docs",
    ]
    for candidate in candidates:
        if candidate.exists():
            return str(candidate.relative_to(root))
    return None


def detect_agent_docs(repo_path: Path, root: Path) -> list[str]:
    result: list[str] = []
    for name in AGENT_DOCS:
        candidate = repo_path / name
        if candidate.exists():
            result.append(str(candidate.relative_to(root)))
    return result


def detect_smoke(repo_name: str, repo_path: Path) -> tuple[str | None, str | None]:
    if repo_name in SMOKE_RULES:
        return SMOKE_RULES[repo_name]
    if repo_name in DOCS_ONLY_REPOS:
        return None, "docs-only"
    if (repo_path / "Cargo.toml").exists():
        return "cargo test --locked", "smoke"
    if (repo_path / "go.mod").exists():
        return "go test ./...", "smoke"
    if (repo_path / "package.json").exists():
        return "npm run build", "smoke"
    if (repo_path / "CMakeLists.txt").exists():
        return "cmake -S . -B build && cmake --build build && ctest --test-dir build", "smoke"
    if (repo_path / "Makefile").exists():
        return "make test", "env-heavy"
    return None, None


def build_repo_record(root: Path, repo_path: Path) -> RepoRecord:
    relative = repo_path.relative_to(root)
    _, theme, repo_name = relative.parts[:3]
    origin_kind = "workspace"
    readme = repo_path / "README.md"
    smoke_command, proof_level = detect_smoke(repo_name, repo_path)
    stack = detect_stack(repo_path)
    tags = [origin_kind, theme, stack, derive_pair_id(repo_name)]
    if proof_level:
        tags.append(proof_level)
    return RepoRecord(
        id=f"{origin_kind}:{repo_name}",
        path=str(relative),
        family=derive_pair_id(repo_name),
        theme=theme,
        origin_kind=origin_kind,
        pair_id=derive_pair_id(repo_name),
        primary_stack=stack,
        readme_path=str(readme.relative_to(root)) if readme.exists() else None,
        docs_entry=detect_docs_entry(repo_path, root),
        smoke_command=smoke_command,
        proof_level=proof_level,
        agent_docs=detect_agent_docs(repo_path, root),
        tags=sorted(set(tags)),
    )


def iter_repo_dirs(root: Path) -> list[Path]:
    repos: list[Path] = []
    for top in TOP_LEVELS:
        top_dir = root / top
        if not top_dir.exists():
            continue
        for theme_dir in sorted(p for p in top_dir.iterdir() if p.is_dir() and p.name in THEMES):
            repos.extend(sorted(p for p in theme_dir.iterdir() if p.is_dir()))
    return repos


def build_repo_index(root: Path | None = None) -> list[RepoRecord]:
    resolved_root = get_lab_root(root)
    return [build_repo_record(resolved_root, repo_path) for repo_path in iter_repo_dirs(resolved_root)]


def build_pair_map(index: list[RepoRecord]) -> dict[str, dict[str, RepoRecord]]:
    pairs: dict[str, dict[str, RepoRecord]] = {}
    for record in index:
        pairs.setdefault(record.pair_id, {})[record.origin_kind] = record
    return pairs


def lookup_repo(index: list[RepoRecord], selector: str) -> RepoRecord:
    exact = [
        record
        for record in index
        if selector in {record.id, record.path, Path(record.path).name, record.pair_id}
    ]
    if len(exact) == 1:
        return exact[0]
    partial = [
        record
        for record in index
        if selector in record.id or selector in record.path or selector in record.pair_id
    ]
    candidates = exact or partial
    if not candidates:
        raise KeyError(f"No repo matched selector '{selector}'.")
    if len(candidates) > 1:
        workspace_matches = [record for record in candidates if record.pair_id == selector and record.origin_kind == "workspace"]
        if len(workspace_matches) == 1:
            return workspace_matches[0]
    if len(candidates) > 1:
        choices = ", ".join(record.id for record in candidates)
        raise KeyError(f"Ambiguous repo selector '{selector}'. Matches: {choices}")
    return candidates[0]


def format_records(records: list[RepoRecord]) -> str:
    rows = [
        (
            record.id,
            record.theme,
            record.origin_kind,
            record.primary_stack,
            record.proof_level or "-",
            record.path,
        )
        for record in records
    ]
    headers = ("repo_id", "theme", "origin", "stack", "proof", "path")
    widths = [len(header) for header in headers]
    for row in rows:
        for index, value in enumerate(row):
            widths[index] = max(widths[index], len(value))
    lines = [
        "  ".join(header.ljust(widths[index]) for index, header in enumerate(headers)),
        "  ".join("-" * width for width in widths),
    ]
    for row in rows:
        lines.append("  ".join(value.ljust(widths[index]) for index, value in enumerate(row)))
    return "\n".join(lines)


def cli(root: Path | None = None) -> int:
    parser = argparse.ArgumentParser(description="Index the local lab repositories.")
    parser.add_argument("--json", action="store_true", help="Emit JSON instead of a table.")
    parser.add_argument("--repo", help="Return only one repo by id, pair id, path, or basename.")
    parser.add_argument("--theme", help="Filter by theme.")
    parser.add_argument("--origin-kind", choices=("workspace",), help="Filter by origin.")
    args = parser.parse_args()

    index = build_repo_index(root)
    if args.repo:
        record = lookup_repo(index, args.repo)
        print(json.dumps(record.to_dict(), indent=2))
        return 0

    records = index
    if args.theme:
        records = [record for record in records if record.theme == args.theme]
    if args.origin_kind:
        records = [record for record in records if record.origin_kind == args.origin_kind]

    if args.json:
        print(json.dumps([record.to_dict() for record in records], indent=2))
    else:
        print(format_records(records))
    return 0


if __name__ == "__main__":
    raise SystemExit(cli())
