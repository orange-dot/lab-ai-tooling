---
name: lionsos-composition-catalog
description: pc4-microkit-studio specific — verify the `ipc-contracts` composition catalog is consistent with component wiring and shared-region declarations. Use when touching `crates/ipc-contracts`, adding/removing a PD edge, or updating the committed library snapshot whose mismatch the smoke path would flag.
allowed-tools: Read, Grep, Glob
---

# lionsos-composition-catalog

## What it does

pc4-microkit-studio's canonical smoke (`bash scripts/smoke.sh`) checks
that the committed composition index still matches the committed
library snapshot. This skill catches the mismatch earlier, before
smoke runs.

## Scope

Specific to
`workspace/systems/pc4-microkit-studio-remote-up-21-4/crates/ipc-contracts/`
and its relationship to:

- `crates/surface-in/`
- `crates/designer-service/`
- `compositions/`
- any `.system` or composition manifest that consumes the catalog

## Checks

- Every shared region declared in `ipc-contracts` has at least one
  producer and one consumer PD in the composition.
- Every typed contract (snapshot shape) has a version that matches the
  catalog index.
- Every notification posture declared for an edge matches the
  notification channels in the composition.
- Edge classes in the catalog are enumerated in the composition. The
  repo uses "edge class, shared region, notification posture" as the
  naming triple — preserve it.

## Procedure

1. Load the catalog from `crates/ipc-contracts/`.
2. Parse the current composition.
3. For each catalog edge, confirm the triple (class, region, posture)
   appears in the composition.
4. For each composition edge, confirm it is declared in the catalog.
5. Report mismatches as pairs, not individual misses — this makes the
   fix obvious.

## Related

- `lionsos-component-wiring` — for component declaration consistency.
- `microkit-system-description` — for the `.system` output of the
  composition.
- `sel4-integrated-systems-reviewer` (existing global agent) — escalate
  when a catalog change implies an authority model change.
