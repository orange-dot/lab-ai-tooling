---
name: experiment-evidence-operator
description: Use when planning, running, or reviewing experiment-heavy work in the lab that depends on artifacts, baselines, logs, fixtures, or proof outputs instead of only source changes.
---

# Experiment Evidence Operator

## Overview

This skill keeps experiments honest by requiring named runs, explicit artifacts, and evidence summaries. Use it for benchmark-heavy, bench/sim-heavy, or operator-run workflows where the output matters as much as the code.

## Workflow

1. Name the experiment boundary: what is being tested, compared, or proven.
2. Identify the canonical run command or smoke path.
3. Identify expected artifacts before running anything.
4. After the run, use `evidence-pack` to collect sources and outputs.
5. Summarize baseline, latest run, and remaining unknowns separately.

## Best Targets

- `workspace/research/kg-rag-agent-eval-lab`
- `workspace/systems/pc4-microkit-studio`
- `workspace/systems/mamit-sint-hw-remote-up-21-4`
- `workspace/systems/mamut-diverter-remote-up-21-4`
- `plugins/evidence-pack`

## References

- [evidence-targets.md](references/evidence-targets.md)
