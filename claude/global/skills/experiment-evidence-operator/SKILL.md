---
name: experiment-evidence-operator
description: Keep experiment-heavy lab work honest with named runs, explicit artifacts, baselines, and evidence summaries. Use when planning, running, or reviewing benchmark, bench/sim, fixture, or proof-output work — kg-rag-agent-eval-lab, pc4-microkit-studio, mamit-sint-hw, mamut-diverter — or whenever a claim depends on run artifacts, logs, fixtures, or baselines rather than only source changes.
allowed-tools: Read, Grep, Glob, Bash
---

# Experiment Evidence Operator

## Overview

This skill keeps experiments honest by requiring named runs, explicit artifacts, and evidence summaries. Use it for benchmark-heavy, bench/sim-heavy, or operator-run workflows where the output matters as much as the code.

The lab root is `${LAB_ROOT}/`; all `workspace/` and `plugins/` paths in this skill and its references are relative to it.

## Workflow

1. Name the experiment boundary: what is being tested, compared, or proven.
2. Identify the canonical run command or smoke path.
3. Identify expected artifacts before running anything.
4. After the run, use the `plugins/evidence-pack` tooling to collect sources and outputs.
5. Summarize baseline, latest run, and remaining unknowns separately.

## Best Targets

- `workspace/research/kg-rag-agent-eval-lab`
- `workspace/systems/pc4-microkit-studio`
- `workspace/systems/mamit-sint-hw-remote-up-21-4`
- `workspace/systems/mamut-diverter-remote-up-21-4`
- `plugins/evidence-pack`

## References

- [evidence-targets.md](references/evidence-targets.md)
