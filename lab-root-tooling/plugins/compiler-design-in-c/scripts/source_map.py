#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


PLUGIN_ROOT = Path(__file__).resolve().parents[1]
METADATA_PATH = PLUGIN_ROOT / "references" / "metadata" / "library.json"


def load_metadata() -> dict[str, object]:
    if not METADATA_PATH.exists():
        raise FileNotFoundError(
            f"Missing metadata. Run {PLUGIN_ROOT / 'scripts' / 'build_library.py'} first."
        )
    return json.loads(METADATA_PATH.read_text(encoding="utf-8"))


def contains_query(record: dict[str, object], query: str) -> bool:
    blob = json.dumps(record, sort_keys=True).lower()
    return query.lower() in blob


def emit_record(record: dict[str, object]) -> None:
    title = record.get("title") or record.get("display_title") or record.get("slug")
    print(f"# {title}")
    for key in ("reference_path", "pdf_page_start", "pdf_page_end", "summary"):
        if key in record:
            print(f"{key}: {record[key]}")
    source_paths = record.get("source_paths") or []
    if source_paths:
        print("source_paths:")
        for path in source_paths:
            print(f"- {path}")
    modern_refs = record.get("modern_c_references") or []
    if modern_refs:
        print("modern_c_references:")
        for path in modern_refs:
            print(f"- {path}")
    print()


def main() -> int:
    parser = argparse.ArgumentParser(description="Search the Compiler Design in C source map.")
    parser.add_argument("query", nargs="?", help="Substring to search in sections and themes.")
    args = parser.parse_args()
    metadata = load_metadata()
    records: list[dict[str, object]] = []
    records.extend(metadata.get("sections", []))
    records.extend(metadata.get("themes", []))
    if args.query:
        records = [record for record in records if contains_query(record, args.query)]
    for record in records:
        emit_record(record)
    return 0 if records else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(1)
