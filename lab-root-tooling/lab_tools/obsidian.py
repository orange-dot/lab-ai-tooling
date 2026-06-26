from __future__ import annotations

import argparse
from pathlib import Path

from .discovery import build_repo_index, get_lab_root, lookup_repo
from .evidence import build_bundle


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def export_index(root: Path, vault_path: Path) -> list[Path]:
    index = build_repo_index(root)
    output_paths: list[Path] = []
    lines = ["# Lab Index", ""]
    for theme in sorted({record.theme for record in index}):
        lines.extend([f"## {theme}", ""])
        for record in sorted((item for item in index if item.theme == theme), key=lambda item: item.id):
            lines.append(
                f"- [[Lab Repos/{record.id}|{record.id}]] - `{record.primary_stack}` - `{record.proof_level or 'n/a'}`"
            )
        lines.append("")
    index_path = vault_path / "Lab" / "Lab Index.md"
    write_text(index_path, "\n".join(lines).rstrip() + "\n")
    output_paths.append(index_path)

    for record in index:
        note = "\n".join(
            [
                "---",
                f"repo_id: {record.id}",
                f"theme: {record.theme}",
                f"origin_kind: {record.origin_kind}",
                f"pair_id: {record.pair_id}",
                "---",
                "",
                f"# {record.id}",
                "",
                f"- Path: `{record.path}`",
                f"- Family: `{record.family}`",
                f"- Stack: `{record.primary_stack}`",
                f"- Smoke command: `{record.smoke_command or 'none'}`",
                f"- Docs entry: `{record.docs_entry or 'none'}`",
                "",
            ]
        )
        note_path = vault_path / "Lab" / "Lab Repos" / f"{record.id}.md"
        write_text(note_path, note)
        output_paths.append(note_path)
    return output_paths


def export_evidence(root: Path, vault_path: Path, selector: str) -> Path:
    bundle = build_bundle(root, selector)
    output = vault_path / "Lab" / "Evidence" / f"{bundle.repo_id}.md"
    write_text(output, bundle.summary_md + "\n")
    return output


def cli(root: Path | None = None) -> int:
    parser = argparse.ArgumentParser(description="Export lab metadata into an Obsidian vault.")
    parser.add_argument("--vault-path", required=True, help="Path to the Obsidian vault.")
    parser.add_argument("--repo", help="Optional repo id to export only one evidence note.")
    args = parser.parse_args()

    resolved_root = get_lab_root(root)
    vault_path = Path(args.vault_path).expanduser().resolve()
    if args.repo:
        output = export_evidence(resolved_root, vault_path, args.repo)
        print(output)
    else:
        for path in export_index(resolved_root, vault_path):
            print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(cli())
