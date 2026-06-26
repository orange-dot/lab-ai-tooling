# Lab Tooling Implementation

## What Was Added

- Repo-local plugin marketplace: `.agents/plugins/marketplace.json`
- Ten local plugins under `plugins/`
- Ten repo-local Codex skills under `.agents/skills/`
- Shared Python tooling under `lab_tools/`
- Basic regression tests under `tests/`

## Plugin Commands

- `python3 plugins/lab-index/scripts/index_lab.py`
- `python3 plugins/lab-smoke-orchestrator/scripts/run_smoke.py --repo <selector> --dry-run`
- `python3 plugins/snapshot-diff/scripts/compare_snapshots.py --pair <pair-id>`
- `python3 plugins/contract-drift-auditor/scripts/audit_drift.py --repo <selector>`
- `python3 plugins/evidence-pack/scripts/build_evidence_pack.py --repo <selector>`
- `python3 plugins/obsidian-lab-bridge/scripts/export_obsidian_notes.py --vault-path <vault>`
- `python3 plugins/public-sanitizer/scripts/scan_public_sanitizer.py --repo <selector>`
- `python3 plugins/audio-fixture-catalog/scripts/catalog_audio_fixtures.py`
- `python3 plugins/mamut-lab-runner/scripts/mamut_lab_runner.py start --operation lab.smoke.dry_run --repo <selector>`
- `python3 plugins/mamut-lab-runner/scripts/mamut_lab_runner.py start --operation mamut.codex_pipeline --input-json '{"target":"workspace/product/n8n","idea":"...","dry_run":true}'`
- `python3 plugins/mamut-lab-runner/scripts/mamut_lab_runner.py serve --host 127.0.0.1 --port 8765`
- `python3 plugins/mamut-lab-runner/scripts/mamut_lab_runner.py serve --host 0.0.0.0 --port 8765`
- `python3 plugins/modern-c-library/scripts/build_library.py`
- `python3 plugins/compiler-design-in-c/scripts/build_library.py`

Selectors accept repo ids such as `fork:mamut-sint-sw-main`, pair ids such as `mamut-sint-sw`, or repo basenames.

For `mamut.codex_pipeline`, the runner stages local plugin capabilities into
`runs/mamut-lab-runner/.codex-home`, persists phase artifacts under each run,
and requires a bearer token when bound outside localhost.

## Skill Locations

- `.agents/skills/lab-workspace-map`
- `.agents/skills/obsidian-codex-plugin-dev`
- `.agents/skills/sel4-microkit-systems-review`
- `.agents/skills/formal-proof-readiness`
- `.agents/skills/spec-contract-audit`
- `.agents/skills/rust-audio-runtime-review`
- `.agents/skills/experiment-evidence-operator`
- `.agents/skills/public-research-sanitizer`
- `.agents/skills/agent-control-plane-review`
- `.agents/skills/linux-audio-platform-planning`

## Validation

- `python3 -m unittest discover -s tests`
- `python3 ${HOME}/.codex/skills/.system/skill-creator/scripts/quick_validate.py .agents/skills/<skill-name>`
