---
name: linux-audio-platform-planning
description: Use when planning or restructuring the docs-first Linux audio platform line in this lab, especially ADR work, ownership boundaries, transport planning, lifecycle planning, and prototype scope decisions.
---

# Linux Audio Platform Planning

## Overview

This skill keeps the Linux audio platform line disciplined: ADR-first, boundary-aware, and honest about what belongs in platform versus product repos. Use it for `workspace/platform/mamut-platform-remote-up-21-4`.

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
