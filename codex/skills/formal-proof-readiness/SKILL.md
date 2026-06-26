---
name: formal-proof-readiness
description: Use when a repo mixes runnable smoke proof with formal theorem or proof-assistant work, and you need to separate proven slices from planned proof slices without overstating what is verified.
---

# Formal Proof Readiness

## Overview

This skill separates runnable smoke evidence from formal proof readiness. Use it on `ekk-runtime` and `neuro-simbolic`, or any lab repo where docs, code, and theorem/proof tracks can drift apart.

## Workflow

1. Identify the runnable smoke path first.
2. Identify the formal layer separately: Isabelle, Lean, theorem files, proof docs, or validation project.
3. Record which properties are actually machine-checked today.
4. Record environment-heavy gaps separately from correctness gaps.
5. Do not describe a repo as "formally verified" unless the proof path is reproducible and covers the claimed behavior.

## Output Shape

- `smoke path`
- `formal path`
- `machine-checked scope`
- `known proof gaps`
- `code/proof drift risks`

## References

- [proof-lanes.md](references/proof-lanes.md)
