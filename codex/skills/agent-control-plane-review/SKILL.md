---
name: agent-control-plane-review
description: Use when reviewing agent orchestration, control-plane, MCP, or operator-facing runtime repos in this lab, especially for sandbox posture, persistence, visibility, and operator safety boundaries.
---

# Agent Control Plane Review

## Overview

This skill reviews orchestration and operator-control-plane repos as products, not just codebases. Use it for `cooperations` and `recon-ops` when the question is about workflow truthfulness, safety, visibility, or operator usefulness.

## Review Workflow

1. Identify the execution contract first: sandbox, capabilities, approvals, persistence.
2. Check whether CLI, UI, and MCP surfaces describe one coherent runtime model.
3. Check whether task history, artifacts, and failure visibility are inspectable.
4. Check whether automation is bounded enough for a human operator to trust.
5. Distinguish product usefulness from autonomy overreach.

## What To Flag

- invisible side effects
- loose or underspecified MCP tool scope
- persistence without clear provenance
- operator UI that hides the real execution contract
- safety posture that exists only in docs, not in runtime surfaces

## References

- [control-plane-targets.md](references/control-plane-targets.md)
