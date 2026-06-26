---
name: obsidian-codex-plugin-dev
description: Use when implementing or reviewing the Obsidian plugins in this lab, especially those that call the local Codex CLI, manage note metadata, or export vault-facing outputs.
---

# Obsidian Codex Plugin Dev

## Overview

This skill covers the local Obsidian plugin family in the lab: Learning Coach, Research Operator, Vault Translator, and the PKM starter kit patterns around them. Use it when the task touches plugin manifests, `package.json`, note-backed workflows, or local `codex` invocation.

## Workflow

1. Start with the target repo from [plugin-targets.md](references/plugin-targets.md).
2. Inspect `manifest.json`, `package.json`, `src/`, and the README command list before changing behavior.
3. Preserve the local-first posture: local vault, local filesystem, local `codex`, no hidden cloud dependency.
4. Treat note frontmatter and vault path conventions as public contract surfaces.
5. Validate with `npm run build` when the repo exposes it.

## Rules

- Do not add remote-service assumptions when the existing plugin is explicitly local-first.
- Keep command names, note metadata, and vault folder behavior explicit.
- When a change touches `codex` execution, also inspect timeout, model/profile overrides, and failure messaging.
- Prefer incremental changes inside an existing plugin repo over inventing a new plugin if the capability already fits one of the three active Obsidian codebases.

## References

- [plugin-targets.md](references/plugin-targets.md)
