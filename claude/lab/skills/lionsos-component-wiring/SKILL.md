---
name: lionsos-component-wiring
description: Cross-check a LionsOS project's Makefile, component `.mk` includes, and `meta.py` against declared components and against the `.system` XML. Use whenever a component is added, renamed, or moved in mamut-music-os or a pc4-microkit-studio Microkit subtree.
allowed-tools: Read, Grep, Glob
---

# lionsos-component-wiring

## What it does

Catches the most common LionsOS wiring bugs: a component declared in one
place (source tree, `.system`, `meta.py`, `Makefile`) but missing in
another.

## The wiring triangle

Every LionsOS component must appear consistently in at least:

1. **Source tree** — a directory under `components/` (or equivalent)
   with its own `.c`/`.rs` sources.
2. **Build rules** — a `.mk` file or entry in a top-level `Makefile` or
   `lionsos_*.mk` compilation rule.
3. **System composition** — either a `<protection_domain>` in the
   `.system` file, or an entry consumed by `meta.py` that generates the
   `.system`.
4. **Meta generator** — `meta.py` (when present) must know about the
   component before it can produce the composition.

A component that appears in (1) but not (2) does not build. A component
that appears in (1) + (2) but not (3) never instantiates. Etc.

## Procedure

1. Enumerate components from each of the four sources above.
2. Produce a 4-column table: Component · Source · Build · System · Meta.
3. Flag every row with any empty cell. These are the bugs.
4. Additionally flag:
   - components whose Makefile references a `.c` that no longer exists
   - `.system` PDs whose `program_image` does not map to any built
     binary
   - `meta.py` entries with typos in component names
5. Cross-reference channel and memory-region names across `.system` and
   any top-level IPC contract (e.g. `crates/ipc-contracts` in
   pc4-microkit-studio).

## Related

- `microkit-system-description` — `.system` XML internal lint.
- `lionsos-composition-catalog` — pc4-microkit-studio's composition
  catalog view.
- `sddf-driver-shape` — driver-specific shape check.
