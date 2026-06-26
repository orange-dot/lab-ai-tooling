---
name: hardware-software-pair-diff
description: Cross-repo identity / contract parity check between mamut-sint-sw (EPM1) and mamit-sint-hw (EPM2). Verifies macro set, parameter bounds, wire-contract versions, and sprint posture stay aligned across the two product lines. Use when changes touch shared identity or patch schema.
allowed-tools: Read, Grep, Glob
---

# hardware-software-pair-diff

## What it does

`Mamut EPM` is a program with two lines:

- **EPM1** = `workspace/systems/mamut-sint-sw-remote-up-21-4` (software).
- **EPM2** = `workspace/systems/mamit-sint-hw-remote-up-21-4` (hardware —
  note the `mamit` typo, preserve it).

The two lines share identity vocabulary and some contracts. Drift
between them makes the "same instrument, two expressions" promise a
lie. This skill catches drift before it ships.

## Parity set

1. **Identity macros**:
   `Horizont`, `Pec`, `Baklja`, `Gravitacija`. Both repos must
   enumerate the same set.
2. **Parameter bounds** — any parameter shared between sw and hw must
   have identical bounds (or hw must declare a documented subset).
3. **Wire contracts** — if there is a serialized patch or MIDI
   mapping exchanged between sw and hw, its schema version must match.
4. **Sprint posture** — `README.md` in each repo declares sprint
   status. Flag when a shared feature is "implemented" on one side
   and "in progress" on the other.
5. **PC4 rig references** — both repos may reference the Kurzweil
   PC4 as the external controller. If one updates the rig, the other
   should be informed.

## Procedure

1. Read identity crates on both sides:
   - sw: `mamut-sint-sw/crates/mamut-identity/`
   - hw: equivalent source in `mamit-sint-hw`; if absent, report
     "hw has no identity crate" rather than fabricating.
2. Read parameter registries:
   - sw: `mamut-params`.
   - hw: equivalent or docs/spec references.
3. Enumerate wire/patch contracts on both sides.
4. Read both READMEs for sprint posture.
5. Produce a parity table with status per row.

## Output

```
Parity check: EPM1 (mamut-sint-sw) ↔ EPM2 (mamit-sint-hw)

Identity macros:     match / drift
Parameter bounds:    match / drift / hw-subset
Wire contracts:      match / drift
Sprint posture:      synced / diverged (list)
Rig references:      synced / diverged

Notable drift:
  - ...
```

## Related

- `mamut-program-map` — to confirm repo identities.
- `toml-patch-schema` — for patch-level schema checks.
- `rust-cargo-workspace-inspector` — for the two workspaces' crate
  graphs.
