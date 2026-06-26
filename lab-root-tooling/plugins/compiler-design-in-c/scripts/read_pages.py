#!/usr/bin/env python3
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[3]
PDF_PATH = REPO_ROOT / "compilerDesignInC.pdf"
TOTAL_PDF_PAGES = 986


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Extract a narrow page range from compilerDesignInC.pdf."
    )
    parser.add_argument("start", type=int, help="First PDF page, 1-based.")
    parser.add_argument("end", type=int, nargs="?", help="Last PDF page, 1-based.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    end = args.end if args.end is not None else args.start
    if args.start < 1 or end < args.start or end > TOTAL_PDF_PAGES:
        print(
            f"error: expected page range within 1-{TOTAL_PDF_PAGES}, got {args.start}-{end}",
            file=sys.stderr,
        )
        return 2
    if not PDF_PATH.exists():
        print(f"error: missing source PDF: {PDF_PATH}", file=sys.stderr)
        return 1
    try:
        completed = subprocess.run(
            [
                "pdftotext",
                "-layout",
                "-f",
                str(args.start),
                "-l",
                str(end),
                str(PDF_PATH),
                "-",
            ],
            check=False,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
    except FileNotFoundError:
        print("error: pdftotext is required", file=sys.stderr)
        return 1
    if completed.returncode != 0:
        sys.stderr.write(completed.stderr)
        return completed.returncode
    sys.stdout.write(completed.stdout)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
