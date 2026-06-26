---
name: project-smoke-runner
description: Dispatch to the canonical smoke path of a named lab project (CMake+CTest, cargo check, scripts/smoke.sh, py_compile, make test). Use when the user asks to "smoke", "quickly check", or "verify the build" of a specific project. Do NOT use for full builds — smoke only.
allowed-tools: Read, Bash
---

# project-smoke-runner

## What it does

Runs the **shortest trustworthy proof** that a given project in the lab is
alive. Never attempts a full build.

## Per-project smoke registry

As declared by each project's own README. Preserve these exactly.

| Project (location)                                       | Smoke command |
|----------------------------------------------------------|---|
| `workspace/systems/ekk-runtime`                          | `cmake -S . -B build && cmake --build build && ctest --test-dir build --output-on-failure` |
| `workspace/systems/pc4-microkit-studio`                  | `bash scripts/smoke.sh` |
| `workspace/systems/mamut-diverter-remote-up-21-4`        | `make test` |
| `workspace/platform/cooperations`                        | `go build -o coop ./cmd/coop && ./coop run --dry-run "smoke"` |
| `workspace/platform/superplane-remote-up-21-4`           | `make test-unit` (verify against `Makefile`) |
| `workspace/systems/mamut-sint-sw-remote-up-21-4`         | `cargo check --workspace --locked` |
| `workspace/systems/mamut-os-remote-up-21-4`              | — (umbrella snapshot, no root smoke; smoke individual subtrees) |
| `workspace/systems/mamut-music-os-remote-up-21-4`        | — (canonical command lives in README; re-read before invoking) |
| `workspace/systems/mamit-sint-hw-remote-up-21-4`         | `cargo check --workspace --locked` |

## Procedure

1. Resolve the project name to a directory using `lab-inventory` logic.
2. Look up the project in the table above. If missing from the table,
   read the project's README and report the declared smoke path without
   executing anything unfamiliar.
3. Run only the declared smoke command. Do not improvise.
4. Report exit code, duration, and the last ~20 lines of output.

## Safety

- Umbrella snapshots (`mamut-os*`) intentionally have no root smoke. Do not
  fabricate one.
- Docs-only projects (e.g. `mamut-platform-remote-up-21-4`) do not take
  source smoke. If asked, confirm they are docs-only.
- If a hardware-dependent smoke path is declared (e.g. rig-bound tests),
  skip it unless the user explicitly confirms the rig is present.

## Related

- `/lab smoke` slash command — thin wrapper.
- `lab-inventory` — to resolve project name to directory.
