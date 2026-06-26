---
name: toml-patch-schema
description: Validate mamut-sint-sw factory patches (TOML) against the `mamut-patch` crate schema and flag identity/macro drift against `mamut-identity`. Use when editing factory patches, adding new identity macros, or reviewing patch-bank additions.
allowed-tools: Read, Grep, Glob
---

# toml-patch-schema

## What it does

Applies the patch-validation rules already encoded in the
`mamut-sint-sw` workspace:

- `mamut-patch` crate owns the canonical TOML patch model.
- `mamut-identity` crate owns macro-to-identity resolution.
- Factory patches live in the patch bank; playback ergonomics are
  validated by `xtask`.

This skill catches schema-level drift *before* `cargo test` or
`xtask validate-patch` runs.

## Identity macros (canonical, do not rename)

The shared identity vocabulary across EPM1 and EPM2 is fixed:

- `Horizont`
- `Pec`
- `Baklja`
- `Gravitacija`

A patch that introduces a new macro name without a matching entry in
`mamut-identity` is invalid.

## Checks

1. **Schema shape** — each `[patch]` section has required fields
   (verify against `mamut-patch` crate source).
2. **Macro references** — every macro referenced exists in
   `mamut-identity`.
3. **Parameter bounds** — every parameter value fits the declared
   bounds in `mamut-params`.
4. **Sprint lineage** — per `README.md`, Sprints 1–4 are implemented
   and Sprint 5 is in progress. Flag patches that reference
   Sprint-5+ features not yet merged.
5. **Line-line compatibility** — if a patch claims EPM1/EPM2 parity,
   cross-reference with `hardware-software-pair-diff`.

## Procedure

1. Identify the patch TOML file(s).
2. Load the schema from `mamut-patch/src/` (struct + serde
   attributes).
3. Load identity macros from `mamut-identity/src/`.
4. Load parameter bounds from `mamut-params/src/`.
5. Validate the patch against all three.
6. Report violations with the TOML key path and the offending value.

## Related

- `rust-cargo-workspace-inspector` — for the crate graph.
- `hardware-software-pair-diff` — for EPM1/EPM2 parity.
- `dsp-rust-hot-path` — for patches that touch DSP parameter paths.
- `rust-systems-implementer` (global) — escalate for schema changes.
