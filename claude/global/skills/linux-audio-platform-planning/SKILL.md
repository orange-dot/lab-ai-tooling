---
name: linux-audio-platform-planning
description: Plan and restructure the docs-first Linux audio platform line (mamut-platform) — ADR work, platform-vs-product ownership boundaries, transport and session-bridge planning, lifecycle and prototype scope decisions. Use whenever the user touches mamut-platform docs, proposes or revises an ADR there, asks where a capability belongs (platform versus product repo), or plans transport, session, or lifecycle work for the Linux audio platform.
allowed-tools: Read, Grep, Glob, Bash
---

# Linux Audio Platform Planning

## Overview

This skill keeps the Linux audio platform line disciplined: ADR-first, boundary-aware, and honest about what belongs in platform versus product repos. Use it for `workspace/platform/mamut-platform-remote-up-21-4`.

The lab root is `${LAB_ROOT}/`; all `workspace/` paths in this skill and its references are relative to it, and the `docs/` paths in the references are relative to the mamut-platform repo.

## Planning Workflow

1. Start from the boundary question: platform ownership versus product ownership.
2. Check whether the change belongs in docs/ADR planning or in runtime implementation elsewhere.
3. Preserve the design rule that Linux tooling must not become the accidental owner of trusted runtime truth.
4. When planning transport or session work, keep lifecycle, authority, and degrade semantics explicit.
5. Record decisions in ADR terms, not only in roadmap prose.

## Good Uses

- new ADR
- backlog cleanup
- prototype scope boundary
- host boundary clarification
- session bridge architecture refinement

## References

- [platform-doc-set.md](references/platform-doc-set.md)

## Related

- Lab-local skills `adr-workflow` (mechanics of authoring the ADR and
  keeping `docs/adrs/index.md` current), `linux-audio-docs-linter`
  (numbered reading-order index discipline), and `studio-live-bridge-review`
  (evaluating a concrete design change against the authority model) cover
  the execution side of decisions planned here.
