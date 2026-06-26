from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from .discovery import build_repo_index, get_lab_root, lookup_repo

MAX_TEXT_BYTES = 512 * 1024
TEXT_SUFFIXES = {
    ".md",
    ".txt",
    ".rst",
    ".yaml",
    ".yml",
    ".json",
    ".toml",
    ".env",
    ".go",
    ".rs",
    ".c",
    ".h",
    ".py",
    ".ts",
    ".tsx",
    ".js",
}
PATTERNS = {
    "email": re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE),
    "ipv4": re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b"),
    "secret-keyword": re.compile(r"(?i)\b(api[_-]?key|secret|password|bearer|token)\b"),
    "aws-access-key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "replayable-command": re.compile(r"(?i)\b(curl|wget|nmap|sqlmap|msfconsole|hydra)\b"),
}


def read_text(path: Path) -> str:
    if path.suffix.lower() not in TEXT_SUFFIXES or path.stat().st_size > MAX_TEXT_BYTES:
        return ""
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return ""


def scan_text(text: str) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    for line_number, line in enumerate(text.splitlines(), start=1):
        for name, pattern in PATTERNS.items():
            for match in pattern.finditer(line):
                findings.append(
                    {
                        "kind": name,
                        "line": str(line_number),
                        "excerpt": line[max(0, match.start() - 20) : match.end() + 20].strip(),
                    }
                )
    return findings


def scan_repo(root: Path, selector: str) -> list[dict[str, str]]:
    index = build_repo_index(root)
    repo = lookup_repo(index, selector)
    repo_path = root / repo.path
    findings: list[dict[str, str]] = []
    for path in sorted(repo_path.rglob("*")):
        if not path.is_file():
            continue
        text = read_text(path)
        if not text:
            continue
        for finding in scan_text(text):
            findings.append({"path": str(path.relative_to(root)), **finding})
    return findings


def format_findings(findings: list[dict[str, str]]) -> str:
    if not findings:
        return "No sanitizer findings."
    lines: list[str] = []
    for finding in findings[:200]:
        lines.append(
            f"[{finding['kind']}] {finding['path']}:{finding['line']} -> {finding['excerpt']}"
        )
    if len(findings) > 200:
        lines.append(f"... {len(findings) - 200} more findings")
    return "\n".join(lines)


def cli(root: Path | None = None) -> int:
    parser = argparse.ArgumentParser(description="Scan a repo for public-release sanitizer findings.")
    parser.add_argument("--repo", required=True, help="Repo id, pair id, path, or basename.")
    parser.add_argument("--json", action="store_true", help="Emit JSON.")
    args = parser.parse_args()

    findings = scan_repo(get_lab_root(root), args.repo)
    if args.json:
        print(json.dumps(findings, indent=2))
    else:
        print(format_findings(findings))
    return 0


if __name__ == "__main__":
    raise SystemExit(cli())
