---
name: lab-workspace-map
description: Map a task onto the correct repo, repo family, and canonical smoke path inside the lab at ${LAB_ROOT}. Use whenever a request spans multiple lab repos, the right home for a change is unclear, a repo family (obsidian/platform/systems/research/product) must be selected, or a smoke/validation entrypoint is needed before making claims about repo health — consult it before any cross-repo work in the lab.
allowed-tools: Read, Grep, Glob, Bash
---

# Lab Workspace Map

## Overview

This skill maps a task onto the correct repo family and validation entrypoint inside the local lab. Use it before cross-repo work and whenever the right home for a change is unclear.

The lab root is `${LAB_ROOT}/`; all `workspace/` and `archives/` paths in this skill and its references are relative to it.

## Workflow

1. Determine the domain first: `obsidian`, `platform`, `systems`, `research`, or `product`.
2. Prefer `workspace/` for current implementation, local changes, and active product direction.
3. Treat `archives/` as provenance only; do not assume an extracted baseline exists.
4. Use the canonical smoke path if one exists before making claims about repo health.
5. For historical baseline comparison, first verify that both extracted sides exist; the transferred machine has no active `forks/` tree.

## Selection Rules

- Use [repo-families.md](references/repo-families.md) to map the request to the correct family.
- Use [smoke-paths.md](references/smoke-paths.md) to find the validation entrypoint and proof level.
- Use [fork-workspace-pairs.md](references/fork-workspace-pairs.md) only to check whether a requested baseline comparison is currently possible.

## Output Expectations

- Name the chosen repo path explicitly.
- State that active work belongs under `workspace/`.
- Include the smoke command when one exists.
- If the task is cross-repo, list the minimum repo set instead of dumping the whole lab.

## Related

- Lab-local skills `lab-inventory` (one-screen project listing reconciled
  against `LAB_LAYOUT.md`), `mamut-program-map` (Mamut program vocabulary →
  repo resolution), and `project-smoke-runner` (actually dispatching the
  smoke command) cover the adjacent steps once the repo is chosen.
