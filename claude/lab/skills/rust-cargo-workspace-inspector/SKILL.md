---
name: rust-cargo-workspace-inspector
description: Map the crate graph of a Rust Cargo workspace, resolve `xtask` commands, surface unused workspace members and path-dependency cycles. Use when entering `mamut-sint-sw`, `pc4-microkit-studio`, or `mamit-sint-hw` and needing a quick view of the workspace shape.
allowed-tools: Read, Grep, Glob, Bash
---

# rust-cargo-workspace-inspector

## What it does

Produces a fast map of a Cargo workspace:

- the crate graph (who depends on whom, by path)
- the `xtask` command surface
- unused workspace members (declared in root `Cargo.toml` but not
  depended on by any binary or example)
- suspected path cycles

## In-lab targets

| Repo | Primary crates / tools |
|---|---|
| `workspace/systems/mamut-sint-sw-remote-up-21-4` | `mamut-params`, `mamut-patch`, `mamut-identity`, plus engine/DSP crates. `xtask` orchestrates factory banks, patch validation, playback ergonomics. |
| `workspace/systems/pc4-microkit-studio` | `ipc-contracts`, `surface-in`, `designer-service`, plus composition catalog and binaries under `binaries/`. |
| `workspace/systems/mamit-sint-hw-remote-up-21-4` | mixed: Rust + Dioxus UI (Dioxus.toml) + hardware/sim. |

## Procedure

1. Read root `Cargo.toml` — note `[workspace] members` and
   `resolver`.
2. For each member crate, read its `Cargo.toml` — note its path
   dependencies and features.
3. Build the adjacency map.
4. List `xtask` subcommands by grepping `xtask/src/main.rs` for the
   CLI dispatch.
5. Identify unused members (members declared but depended on by
   nothing in the workspace).
6. Identify unusually deep path-dep chains or suspicious cycles.

## Output shape

```
Workspace: <path>
Members (N):
  crate-a   → depends: crate-b, crate-c    | features: [...]
  crate-b   → (leaf)
  ...

xtask commands:
  - build-factory-bank
  - validate-patch
  - ...

Unused members:
  - ...  (or "none")

Cycles / anomalies:
  - ...  (or "none detected")
```

## Related

- `toml-patch-schema` — for mamut-sint-sw patch validation pipeline.
- `dsp-rust-hot-path` — for audio-callback sensitive crates.
- `lionsos-composition-catalog` — for pc4-microkit-studio.
- `rust-systems-implementer` (existing global agent) — escalate when
  shape changes are warranted.
