---
description: Run a bilingual (EN ↔ SR ↔ SR-CYRL) structural drift check on a project's docs.
argument-hint: "[--project <name>] [--path <relative-path>]"
allowed-tools: Read, Grep, Glob
---

# /bilingual-check

Invoke the `bilingual-pair-diff` skill on a project's bilingual docs.

## Resolution

- If `--project <name>` is given, resolve the project via the same
  rules as `/lab-pick` and look for canonical doc roots inside it.
- If `--path <relative-path>` is given, treat that path as the EN
  document and look for sibling SR/SR-CYRL versions.
- If neither, look at the current working directory.

## Behavior

1. Locate the EN/SR/SR-CYRL set.
2. Hand off to `bilingual-pair-diff`.
3. Print findings grouped by severity (`blocker`, `concern`, `nit`).

## Out of scope

- Translating prose. The translator agents do that.
- Editing files. This command reports drift; it does not fix.
