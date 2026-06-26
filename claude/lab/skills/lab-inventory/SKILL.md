---
name: lab-inventory
description: List every project in workspace/ grouped by theme. Flag each with presence of its own CLAUDE.md / AGENTS.md and its known smoke path. Use when the user asks "what's in this lab", "list projects", or needs a one-screen overview before diving into a specific repo. Reads LAB_LAYOUT.md as the human-readable index and reconciles with actual directory state.
allowed-tools: Read, Glob, Grep, Bash
---

# lab-inventory

## What it does

Produces a table of every extracted project in the lab, grouped by theme
(`systems`, `platform`, `obsidian`, `research`, `product`) under
`workspace/` (the lab is workspace-only; `forks/` is retired).

For each project it flags:

- whether the project ships its own `CLAUDE.md` and/or `AGENTS.md`
- whether a canonical smoke path exists (see `project-smoke-runner` skill)

## Procedure

1. Read `LAB_LAYOUT.md` at the lab root as the human-readable index of
   what should exist (it can lag the tree — reconcile against disk).
2. Walk `workspace/*/*/` to see what actually exists.
3. For each project directory, check for `CLAUDE.md` and `AGENTS.md` at
   depth 1.
4. Preserve the typo `mamit-sint-hw` (do not "fix" it to `mamut-sint-hw`).
5. Report drift: projects listed in `LAB_LAYOUT.md` but missing on disk,
   or projects on disk but not listed.

## Output shape

One table, rows ordered by theme → project name. Columns: Project · Theme
· Own CLAUDE · Own AGENTS · Smoke.

End with a short block listing any drift vs. `LAB_LAYOUT.md`, or "no drift"
if clean.

## Related

- `project-smoke-runner` — run a given project's smoke path.
- `mamut-program-map` — resolve Mamut-specific vocabulary to repo names.
