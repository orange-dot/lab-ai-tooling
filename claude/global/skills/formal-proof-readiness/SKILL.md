---
name: formal-proof-readiness
description: Separate runnable smoke evidence from formal proof readiness in lab repos that mix both — ekk-runtime (Isabelle/AutoCorres) and neuro-simbolic (Lean). Use whenever the user asks what is "formally verified", wants a proof-posture review, or a repo's docs and theorem files might overstate machine-checked coverage — any time smoke success and theorem readiness risk being merged into one claim.
allowed-tools: Read, Grep, Glob, Bash
---

# Formal Proof Readiness

## Overview

This skill separates runnable smoke evidence from formal proof readiness. Use it on `ekk-runtime` and `neuro-simbolic`, or any lab repo where docs, code, and theorem/proof tracks can drift apart.

The lab root is `${LAB_ROOT}/`; all `workspace/` and `archives/` paths in this skill and its references are relative to it.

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

## Related

- Lab-local skill `isabelle-autocorres-run` (in the lab's `.claude/skills/`)
  actually runs the ekk-runtime Isabelle session — opt-in only, when the
  user explicitly asks and Isabelle is installed. This skill assesses
  posture; that one executes the proof lane.
