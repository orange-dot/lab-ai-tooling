#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


SYSTEM_SKILL_NAMES = {
    "imagegen",
    "openai-docs",
    "plugin-creator",
    "skill-creator",
    "skill-installer",
}


@dataclass(slots=True)
class Action:
    kind: str
    name: str
    source: str | None
    destination: str | None
    action: str
    digest: str | None = None
    detail: str | None = None


def utc_now() -> str:
    return datetime.now(UTC).isoformat()


def find_lab_root(start: Path) -> Path:
    current = start.resolve()
    for candidate in [current, *current.parents]:
        if (candidate / "LAB_LAYOUT.md").exists() and (candidate / ".agents" / "plugins" / "marketplace.json").exists():
            return candidate
    raise FileNotFoundError(f"Could not find lab root from {start}")


def tree_digest(path: Path) -> str:
    digest = hashlib.sha256()
    for item in sorted(p for p in path.rglob("*") if p.is_file()):
        rel = item.relative_to(path).as_posix()
        digest.update(rel.encode("utf-8"))
        digest.update(b"\0")
        digest.update(item.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def iter_standalone_skills(root: Path) -> list[Path]:
    skills: list[Path] = []

    agent_skills = root / ".agents" / "skills"
    if agent_skills.exists():
        skills.extend(sorted(path.parent for path in agent_skills.glob("*/SKILL.md")))

    skills_src = root / ".skills-src"
    if not skills_src.exists():
        return sorted(skills)

    skills.extend(sorted(path.parent for path in skills_src.glob("skill-*/SKILL.md")))

    global_skills = skills_src / "codex-global-skills"
    if global_skills.exists():
        for skill_file in sorted(global_skills.rglob("SKILL.md")):
            skill_dir = skill_file.parent
            rel = skill_dir.relative_to(global_skills)
            if rel.parts and rel.parts[0] == ".system":
                continue
            skills.append(skill_dir)

    # Plugin cache skills are intentionally excluded. They should be exposed by
    # installing their parent Codex plugins, which preserves plugin namespaces.
    unique: dict[str, Path] = {}
    for skill_dir in skills:
        unique[str(skill_dir.resolve())] = skill_dir
    return sorted(unique.values(), key=lambda path: path.as_posix())


def iter_plugin_paths(root: Path) -> list[Path]:
    return sorted(path.parent.parent for path in (root / "plugins").glob("*/.codex-plugin/plugin.json"))


def load_marketplace(root: Path) -> tuple[Path, dict[str, Any]]:
    path = root / ".agents" / "plugins" / "marketplace.json"
    payload = read_json(path)
    if not isinstance(payload, dict) or not isinstance(payload.get("plugins"), list):
        raise ValueError(f"Invalid marketplace shape: {path}")
    return path, payload


def run_command(command: list[str], *, apply: bool) -> tuple[int, str]:
    if not apply:
        return 0, "dry-run"
    completed = subprocess.run(
        command,
        check=False,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    return completed.returncode, completed.stdout.strip()


def read_command(command: list[str]) -> tuple[int, str]:
    completed = subprocess.run(
        command,
        check=False,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    return completed.returncode, completed.stdout.strip()


def json_payload_from_output(output: str) -> str:
    for index, char in enumerate(output):
        if char in "[{":
            return output[index:]
    return output


def validate_plugins(plugin_paths: list[Path], validator: Path, *, apply: bool) -> list[Action]:
    actions: list[Action] = []
    if not validator.exists():
        for plugin_path in plugin_paths:
            actions.append(
                Action(
                    kind="plugin-validation",
                    name=plugin_path.name,
                    source=str(plugin_path),
                    destination=None,
                    action="missing-validator",
                    detail=str(validator),
                )
            )
        return actions

    for plugin_path in plugin_paths:
        code, output = run_command([sys.executable, str(validator), str(plugin_path)], apply=apply)
        actions.append(
            Action(
                kind="plugin-validation",
                name=plugin_path.name,
                source=str(plugin_path),
                destination=None,
                action="validated" if code == 0 else "failed",
                detail=output,
            )
        )
    return actions


def list_configured_marketplaces(*, apply: bool) -> tuple[set[str], str]:
    code, output = read_command(["codex", "plugin", "marketplace", "list"])
    if code != 0:
        return set(), output
    names: set[str] = set()
    for line in output.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("WARNING") or stripped.startswith("MARKETPLACE"):
            continue
        names.add(stripped.split()[0])
    return names, output


def list_installed_plugins(*, apply: bool) -> tuple[set[str], str]:
    code, output = read_command(["codex", "plugin", "list", "--available", "--json"])
    if code != 0:
        return set(), output
    try:
        payload = json.loads(json_payload_from_output(output))
    except json.JSONDecodeError:
        return set(), output
    installed = payload.get("installed", [])
    names = {str(item.get("name")) for item in installed if isinstance(item, dict) and item.get("name")}
    return names, output


def install_marketplace(root: Path, marketplace_name: str, *, apply: bool) -> Action:
    configured, output = list_configured_marketplaces(apply=apply)
    if marketplace_name in configured:
        return Action(
            kind="marketplace",
            name=marketplace_name,
            source=str(root),
            destination=None,
            action="up-to-date",
            detail=output,
        )

    code, add_output = run_command(["codex", "plugin", "marketplace", "add", str(root)], apply=apply)
    return Action(
        kind="marketplace",
        name=marketplace_name,
        source=str(root),
        destination=None,
        action=("added" if apply else "would-add") if code == 0 else "failed",
        detail=add_output,
    )


def install_plugins(marketplace: dict[str, Any], *, apply: bool) -> list[Action]:
    marketplace_name = str(marketplace["name"])
    installed, list_output = list_installed_plugins(apply=apply)
    actions: list[Action] = []
    for item in marketplace["plugins"]:
        if not isinstance(item, dict) or not item.get("name"):
            continue
        name = str(item["name"])
        if name in installed:
            actions.append(
                Action(
                    kind="plugin",
                    name=name,
                    source=f"{name}@{marketplace_name}",
                    destination=None,
                    action="up-to-date",
                    detail=list_output,
                )
            )
            continue
        code, output = run_command(["codex", "plugin", "add", f"{name}@{marketplace_name}"], apply=apply)
        actions.append(
            Action(
                kind="plugin",
                name=name,
                source=f"{name}@{marketplace_name}",
                destination=None,
                action=("installed" if apply else "would-install") if code == 0 else "failed",
                detail=output,
            )
        )
    return actions


def sync_skills(skill_dirs: list[Path], codex_home: Path, *, apply: bool, force: bool) -> list[Action]:
    skills_root = codex_home / "skills"
    actions: list[Action] = []
    for source in skill_dirs:
        name = source.name
        digest = tree_digest(source)
        destination = skills_root / name

        if name in SYSTEM_SKILL_NAMES:
            actions.append(
                Action(
                    kind="skill",
                    name=name,
                    source=str(source),
                    destination=str(destination),
                    action="system-skip",
                    digest=digest,
                )
            )
            continue

        if destination.exists():
            destination_digest = tree_digest(destination)
            if destination_digest == digest:
                action = "up-to-date"
            elif force:
                action = "replaced"
                if apply:
                    shutil.rmtree(destination)
                    shutil.copytree(source, destination)
            else:
                action = "conflict"
            actions.append(
                Action(
                    kind="skill",
                    name=name,
                    source=str(source),
                    destination=str(destination),
                    action=action,
                    digest=digest,
                    detail=None if action != "conflict" else "destination exists with different content",
                )
            )
            continue

        if apply:
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(source, destination)
        actions.append(
            Action(
                kind="skill",
                name=name,
                source=str(source),
                destination=str(destination),
                action="installed",
                digest=digest,
            )
        )
    return actions


def summarize(actions: list[Action]) -> dict[str, Any]:
    counts: dict[str, int] = {}
    for action in actions:
        key = f"{action.kind}:{action.action}"
        counts[key] = counts.get(key, 0) + 1
    return {"counts": counts, "total": len(actions)}


def build_payload(root: Path, codex_home: Path, actions: list[Action], *, apply: bool) -> dict[str, Any]:
    return {
        "generated_at": utc_now(),
        "lab_root": str(root),
        "codex_home": str(codex_home),
        "mode": "apply" if apply else "dry-run",
        "summary": summarize(actions),
        "actions": [asdict(action) for action in actions],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Install local Mamut Lab Codex plugins and skills.")
    parser.add_argument("--apply", action="store_true", help="Perform installation. Without this, only report planned actions.")
    parser.add_argument("--force", action="store_true", help="Replace existing skill directories whose content differs.")
    parser.add_argument("--json", action="store_true", help="Print JSON output.")
    parser.add_argument("--codex-home", type=Path, default=Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")))
    parser.add_argument("--lab-root", type=Path, default=None)
    args = parser.parse_args(argv)

    root = find_lab_root(args.lab_root or Path.cwd())
    codex_home = args.codex_home.expanduser().resolve()
    marketplace_path, marketplace = load_marketplace(root)
    marketplace_name = str(marketplace["name"])
    plugin_paths = iter_plugin_paths(root)
    skill_dirs = iter_standalone_skills(root)
    validator = Path.home() / ".codex" / "skills" / ".system" / "plugin-creator" / "scripts" / "validate_plugin.py"

    actions: list[Action] = []
    actions.extend(validate_plugins(plugin_paths, validator, apply=True))
    actions.append(
        Action(
            kind="marketplace-source",
            name=marketplace_name,
            source=str(marketplace_path),
            destination=str(root),
            action="selected",
        )
    )
    actions.append(install_marketplace(root, marketplace_name, apply=args.apply))
    actions.extend(install_plugins(marketplace, apply=args.apply))
    actions.extend(sync_skills(skill_dirs, codex_home, apply=args.apply, force=args.force))

    payload = build_payload(root, codex_home, actions, apply=args.apply)

    if args.apply:
        write_json(root / "runs" / "codex-tooling-install" / "latest.json", payload)

    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print(json.dumps(payload["summary"], indent=2, sort_keys=True))
        for action in actions:
            print(f"{action.kind}\t{action.name}\t{action.action}")

    failed = [action for action in actions if action.action in {"failed", "missing-validator"}]
    if failed:
        return 1
    if any(action.action == "conflict" for action in actions):
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
