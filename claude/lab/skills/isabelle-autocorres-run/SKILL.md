---
name: isabelle-autocorres-run
description: Opt-in runner for the AutoCorres/Isabelle session under `workspace/systems/ekk-runtime/docs/isabelle/`. Only invoke when the user explicitly asks for it and Isabelle is installed — this is not part of any default smoke path.
allowed-tools: Read, Grep, Glob, Bash
---

# isabelle-autocorres-run

## What it does

The `ekk-runtime` repo carries Isabelle/AutoCorres proof material under
`docs/isabelle/`. It is a third track (alongside the C runtime and any
tests) and is not wired into CI or the repo's smoke script. Running it
requires a local Isabelle install plus the AutoCorres session.

This skill runs that session on demand, collects failures, and reports.

## Procedure

1. Confirm Isabelle is available: `command -v isabelle`. If missing,
   report clearly and stop. Do not attempt a mock or partial run.
2. Confirm the AutoCorres session heap is known — check for a ROOT or
   ROOTS file under `docs/isabelle/` that names the session. If none,
   report and stop.
3. Run `isabelle build -d docs/isabelle -v <session-name>` from the
   repo root.
4. Parse output:
   - lines starting with `*** ` are Isabelle errors — capture file:line
     where available.
   - `Finished <session> (<time>)` lines indicate success.
5. Report:
   - build status (ok / failed)
   - session name
   - error count and top 3 errors with their theory file and one-line
     message
   - total elapsed time if the line is present

## Safety

- Do not modify `.thy` files as part of this skill.
- Do not run `isabelle build -c` (clean) without explicit user consent;
  a clean build of AutoCorres heaps can be very expensive.
- This is an **opt-in** skill — only invoke when the user asks. The
  repo's `scripts/smoke.sh` is the default verification path.

## Related

- `project-smoke-runner` — default verification, which deliberately
  does *not* invoke Isabelle.
