---
name: kicad-schematic-sniff
description: Lightweight heuristic check on a KiCad hardware subtree — verifies the basic file pair (schematic + PCB), BOM presence, and footprint library wiring without requiring a KiCad installation. Use on `mamit-sint-hw` (EPM2) or any other hw-bearing subtree in this lab.
allowed-tools: Read, Grep, Glob
---

# kicad-schematic-sniff

## What it does

`mamit-sint-hw` (preserve the typo) carries KiCad sources. This skill
applies a fast, install-free sniff to verify the project is at least
internally consistent. It does **not** open KiCad and is **not** an
ERC/DRC substitute.

## Checks

1. **File pair.** For each project subdir, both a `*.kicad_sch` and
   `*.kicad_pcb` exist (or, for legacy projects, `*.sch` and
   `*.kicad_pcb` / `*.brd`).
2. **Project file.** A `*.kicad_pro` (or `*.pro` for legacy) is
   present and references the schematic and PCB by relative path.
3. **BOM file.** A `bom/`, `BOM/`, or `*-bom.csv` is present
   somewhere reachable from the project root, or its absence is
   explicitly documented in README.
4. **Footprint and symbol libraries.** `fp-lib-table` and
   `sym-lib-table` reference paths that exist (relative or
   `${KIPRJMOD}`). External lib URLs are flagged for review.
5. **No absolute paths.** `*.kicad_*` files do not contain
   `/home/<name>/`, `/Users/<name>/`, or `C:\Users\<name>\`. Project
   should be portable.
6. **Generated artifacts** (`*-cache.lib`, `*.bak`, `gerbers/`)
   excluded by `.gitignore`, not committed.
7. **README pointer.** A README at the hw root tells a reader which
   subdir is the active project and how to fabricate (or where the
   gerbers live).

## Procedure

1. Locate the hw root (typically `mamit-sint-hw-*/hw/` or equivalent).
2. Glob KiCad files; for each project, check the seven items above.
3. Report file:line where applicable.

## Output

Severities: `blocker`, `concern`, `nit`. This skill never claims
electrical correctness — only structural sanity.

## Related

- `hardware-software-pair-diff` — companion sw/hw identity check.
