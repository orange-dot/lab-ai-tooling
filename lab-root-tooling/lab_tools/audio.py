from __future__ import annotations

import argparse
import json
from pathlib import Path

from .discovery import build_repo_index, get_lab_root

AUDIO_FAMILIES = {
    "mamut-sint-sw",
    "mamit-sint-hw",
    "pc4-microkit-studio",
    "mamut-platform",
    "mamut-music-os",
}
INTEREST_DIRS = {
    "compositions": "composition",
    "patches": "patch",
    "fixtures": "fixture",
    "public-fixtures": "fixture",
    "bench": "bench",
    "models": "model",
    "hardware": "hardware",
    "sim": "simulation",
    "assets": "asset",
}


def catalog(root: Path) -> list[dict[str, str]]:
    items: list[dict[str, str]] = []
    for repo in build_repo_index(root):
        if repo.pair_id not in AUDIO_FAMILIES:
            continue
        repo_path = root / repo.path
        for path in repo_path.rglob("*"):
            if not path.is_file():
                continue
            parts = set(path.relative_to(repo_path).parts)
            matches = [label for directory, label in INTEREST_DIRS.items() if directory in parts]
            if not matches:
                continue
            items.append(
                {
                    "repo_id": repo.id,
                    "category": matches[0],
                    "path": str(path.relative_to(root)),
                    "name": path.stem,
                    "ext": path.suffix,
                }
            )
    return sorted(items, key=lambda item: (item["repo_id"], item["category"], item["path"]))


def format_items(items: list[dict[str, str]]) -> str:
    if not items:
        return "No audio fixtures found."
    lines = ["repo_id  category   path", "------  --------   ----"]
    for item in items[:200]:
        lines.append(f"{item['repo_id']}  {item['category']}  {item['path']}")
    if len(items) > 200:
        lines.append(f"... {len(items) - 200} more items")
    return "\n".join(lines)


def cli(root: Path | None = None) -> int:
    parser = argparse.ArgumentParser(description="Catalog audio fixtures, patches, and compositions.")
    parser.add_argument("--json", action="store_true", help="Emit JSON.")
    args = parser.parse_args()

    items = catalog(get_lab_root(root))
    if args.json:
        print(json.dumps(items, indent=2))
    else:
        print(format_items(items))
    return 0


if __name__ == "__main__":
    raise SystemExit(cli())
