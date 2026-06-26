---
description: Run the AutoCorres/Isabelle proof track for a project that ships one.
argument-hint: "[--project <name>]"
allowed-tools: Read, Grep, Glob, Bash
---

# /proof-check

Run the proof-validation track for a project that ships one. The live
target is the AutoCorres/Isabelle session under
`workspace/systems/ekk-runtime/docs/isabelle/`.

## Resolution

- `--project <name>` resolves like `/lab-pick`.
- Without `--project`, the command works inside the current project
  if it carries `docs/isabelle/`.

## Behavior

1. Invoke `isabelle-autocorres-run`. Refuses to mock if `isabelle` is
   not installed. Reminder: this is opt-in and not part of any default
   smoke path.
2. Print build status, error count, and the top errors.

## Related

- `isabelle-autocorres-run` skill (the actual runner).
