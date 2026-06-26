---
name: skill-research-orchestrator
description: Automates the Obsidian-based research workflow. Use this skill to bind projects, create experiments, execute runs, and append CLI logs/decisions to the Obsidian vault via the research-operator and gemini-obsidian-bridge plugin.
---

# Research Orchestrator

This skill helps you manage the full lifecycle of a research experiment within the `mamut` lab environment, coordinating between the terminal and the Obsidian vault.

## Core Workflow

### 1. Bind a Project
When starting work in a new repository (e.g., `workspace/platform/superplane`), ensure it is bound to the Obsidian research area.
- Command: `research-operator bind <path>` (Note: this is usually done via the Obsidian UI, but you should record the binding in your context).

### 2. Create an Experiment
Before running any tests or experiments, create a dedicated experiment note.
- Goal: Define the hypothesis and expected outcomes.
- Action: Ask the user for the experiment title and create the note.

### 3. Execute a Run
A "Run" is a single execution of a command or script.
- **Mandatory Log Appending:** All significant CLI output from a run MUST be appended to the active Run note in Obsidian.
- **Tool:** Use `plugins/gemini-obsidian-bridge/src/append-run-log.ts`.

Example:
```bash
npm run test | npx ts-node plugins/gemini-obsidian-bridge/src/append-run-log.ts --file path/to/run-note.md
```

### 4. Create Decision Notes
When a run leads to a change in direction or a key finding, document it immediately.
- **Tool:** Use `plugins/gemini-obsidian-bridge/src/create-decision-note.ts`.

Example:
```bash
npx ts-node plugins/gemini-obsidian-bridge/src/create-decision-note.ts --dir path/to/decisions --title "Use Rust for Diverter Core"
```

## Reference Paths

- **Research Plugin Source:** `forks/obsidian/obsidian-research-operator-main/`
- **Obsidian Bridge Plugin:** `plugins/gemini-obsidian-bridge/`
- **Vault Location:** Refer to the `LAB_LAYOUT.md` and user preferences.

## Heuristics

- **Always summarize:** Before appending a huge log, provide a brief AI-generated summary of the findings in the note.
- **Status tracking:** Update the status of experiments from `proposed` to `active` to `completed` in the frontmatter.
- **Baseline Comparison:** After a run, explicitly compare the results against the `baseline` recorded in Obsidian.
