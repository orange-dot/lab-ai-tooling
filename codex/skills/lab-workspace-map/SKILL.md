---
name: lab-workspace-map
description: Use when a request spans multiple repos in this lab, needs the right repo family or fork/workspace side selected, or needs the canonical smoke path, docs entrypoint, or pair mapping before making changes.
---

# Lab Workspace Map

## Overview

This skill maps a task onto the correct repo family and validation entrypoint inside the local lab. Use it before cross-repo work and whenever the right home for a change is unclear.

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
