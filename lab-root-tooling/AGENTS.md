# Repository Guidelines

## Project Structure & Module Organization

This repository is a lab workspace, not a single application. The root tracks layout, documentation, and shared tooling. Active project work happens inside child repositories.

- `archives/`: preserved source ZIPs and tarballs.
- `workspace/<theme>/<project>`: active child repos and working snapshots.
- `plugins/`: repo-local Codex plugin implementations.
- `.agents/skills/`: repo-local skills for lab navigation, review, and planning.
- `lab_tools/`: shared Python modules used by plugins and tests.
- `tests/`: root-level regression tests for lab tooling.
- `runs/`: durable local run artifacts.

Base material remains only in `archives/` as provenance; active work happens
under `workspace/`. Do not assume an extracted base tree exists.

Themes are `systems`, `platform`, `obsidian`, `research`, and `product`. Preserve upstream project names exactly and update `LAB_LAYOUT.md` whenever structure changes. The canonical PC4MS working copy is `workspace/systems/pc4-microkit-studio`.

## Build, Test, and Development Commands

There is no root application build. Use root commands for layout and tooling checks:

- `python3 -m unittest discover -s tests`: run root lab tooling tests.
- `python3 plugins/lab-index/scripts/index_lab.py`: build the normalized lab index.
- `python3 plugins/lab-smoke-orchestrator/scripts/run_smoke.py --repo <selector> --dry-run`: preview a child project smoke command.
- `find workspace -mindepth 2 -maxdepth 2 -type d | sort`: list extracted child projects.

For `plugins/mamut-lab-runner`, run commands from that directory: `make build`, `make test`, and `make smoke-temporal-gateway`.

## Coding Style & Naming Conventions

Python code in `lab_tools/` uses standard library style, type hints, dataclasses, and `snake_case` names. Tests use `unittest` with `test_*` methods. Keep Markdown short and path-specific. Archive names should follow existing patterns such as `project-main.zip`, `project-master.zip`, or `project-remote-up-YYYY-M.zip`; extracted active repos live under `workspace/`.

## Testing Guidelines

Run `python3 -m unittest discover -s tests` after changing `lab_tools/`, root plugins, or skill metadata. When modifying a child project, read its own `AGENTS.md`, `CLAUDE.md`, or README first and run that project's native test command from its directory.

## Commit & Pull Request Guidelines

Recent commits use short, imperative, capitalized subjects, for example `Add Temporal-backed n8n lab runner exhibit`. Keep commits focused on one layout, tooling, or documentation change.

Pull requests should describe the affected paths, explain any archive or snapshot decision, list validation commands run, and include an updated `LAB_LAYOUT.md` for structural changes.

## Security & Configuration Tips

Do not commit secrets, host tokens, or generated run outputs. Keep bearer tokens and local service paths in the environment. When binding lab runner services outside localhost, require the documented bearer-token protection.
