---
name: microkit-system-description
description: Lint and author Microkit `.system` XML against Microkit conventions and the project's own authority model. Use when editing or reviewing a .system file in any Microkit-based project (mamut-music-os, pc4-microkit-studio, mamut-os subtrees).
allowed-tools: Read, Grep, Glob
---

# microkit-system-description

## What it does

Audits a Microkit `.system` XML file for structural correctness and
authority discipline.

## Structural checks

- Root element is `<system>`; valid Microkit schema attributes.
- Every `<protection_domain>` has an explicit `priority`, `budget`, and
  `period` where required.
- Every `<memory_region>` declared once, referenced with matching
  `<map>` permissions and `vaddr`.
- Every `<channel>` endpoint pair declared symmetrically; IDs unique
  per PD.
- No PD references an undeclared memory region or channel.
- No PD has `priority` higher than a parent/supervisor PD if the
  project's authority model forbids it.

## Authority checks

- Cross-reference against the project's authority model:
  - `workspace/platform/mamut-platform-remote-up-21-4/docs/AUTHORITY_MODEL.md`
    for music/studio lines
  - `workspace/systems/mamut-music-os-remote-up-21-4/` (README + docs)
  - `workspace/systems/pc4-microkit-studio/docs/`
- Flag any PD that takes authority that should live in a more trusted
  PD.
- Flag any direct device-memory map that belongs behind an sDDF driver
  — dispatch to `sddf-driver-shape` for the driver shape itself.

## Procedure

1. Read the `.system` file and the project's authority-model doc(s).
2. Run structural checks first; stop on fatal schema error.
3. Run authority checks; produce a ranked list of findings.
4. For each finding, cite the PD name and the rule section of the
   authority doc.

## Related

- `sddf-driver-shape`
- `lionsos-component-wiring`
- `lionsos-composition-catalog`
- `studio-live-bridge-review`
- `sel4-integrated-systems-reviewer` (existing global agent) — escalate
  when the .system change implies a broader boundary shift.
