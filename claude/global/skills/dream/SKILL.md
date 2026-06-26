# /dream — Memory Consolidation System

## Description
Consolidates, prunes, merges, distills, and promotes auto-memories between sessions. Inspired by biological memory consolidation during sleep.

## Instructions

When the user invokes `/dream`, follow this procedure:

### 1. Parse Arguments

Determine the dream mode from the user's input:
- `/dream` → use `default_profile` from `~/.claude/dream.yml`
- `/dream <profile>` → use named profile (quick, deep, end-of-day, focus)
- `/dream --type <type> --strategy <strategy>` → manual override
- Conversational (e.g., "dream but only feedback") → infer type/strategy from context

Read the config file at `~/.claude/dream.yml` to load profile settings.

### 2. Inventory Current Memories

Read `MEMORY.md` index and every referenced memory file. For each memory, extract:
- **name** and **type** from frontmatter
- **content length** (lines)
- **last modified** (from frontmatter date or git if available)
- **semantic summary** (one line)

Present inventory to user as a table:
```
| # | File | Type | Lines | Summary |
```

### 3. Analyze & Plan (The Dream)

Based on the active profile's strategies, analyze memories and build an action plan:

**MERGE** — Find memories with overlapping content:
- Same type, similar topics → propose merging into one
- Look for redundant statements across different memories
- Preserve the most specific/actionable version

**DISTILL** — Find verbose memories:
- Memories over 20 lines → propose condensed version
- Strip examples that repeat the same point
- Keep the rule, the why, and the how-to-apply

**PRUNE** — Find stale or completed memories:
- Project memories older than `prune.stale_days`
- Project memories about completed/merged work
- References to resources that may no longer exist
- Check: is this memory still load-bearing? If unsure, keep it.

**PROMOTE** — Find stable, high-value memories:
- Feedback or user memories unchanged across `promote.min_stable_cycles` cycles
- These are candidates for CLAUDE.md (project-level persistence)
- Format as a proposed CLAUDE.md addition

### 4. Present the Dream Plan

Show the proposed actions grouped by strategy:

```markdown
## Dream Plan — [profile name]

### Merge (N actions)
- 🔀 feedback_testing.md + feedback_no_mocks.md → feedback_testing.md
  Reason: both say "no mocks, use real DB"

### Distill (N actions)
- 📝 user_role.md: 45 lines → ~12 lines
  Keeps: role, preferences, knowledge areas

### Prune (N actions)
- 🗑️ project_auth_rewrite.md
  Reason: PR merged 2026-03-15, no longer relevant

### Promote (N actions)
- ⬆️ feedback_terse_responses.md → CLAUDE.md
  Reason: stable 3+ cycles, fundamental preference
```

### 5. Execute or Await Confirmation

- If `dry_run: true` → show plan, ask "Execute this plan? (all / pick / abort)"
  - **all**: execute everything
  - **pick**: let user select which actions to apply
  - **abort**: cancel
- If `dry_run: false` → execute immediately, show summary after

### 6. Execute Actions

For each approved action:
- **Merge**: combine files, update MEMORY.md index, delete redundant file
- **Distill**: rewrite memory file with condensed content, preserve frontmatter
- **Prune**: delete memory file, remove from MEMORY.md index
- **Promote**: append to CLAUDE.md, optionally keep or prune the source memory

### 7. Write Dream Log

Append a new entry to `DREAM_LOG.md` in the memory directory with YAML frontmatter:

```yaml
---
date: YYYY-MM-DD
profile: <profile used>
actions:
  - type: merge|distill|prune|promote
    files: [affected files]
    into: <result file>  # for merge
    reason: "why"
---

## Notes
<brief human-readable summary of what changed and why>
```

### 8. Report

Show a brief summary:
- Actions taken
- Memory count before/after
- Total lines before/after
- Next recommended dream (based on activity)

## Edge Cases

- **No memories exist**: Report "nothing to dream about" and suggest creating memories first
- **All memories are fresh**: Report "memories are clean, no consolidation needed"
- **Conflict during merge**: Show both versions, ask user to pick or combine
- **Promote target CLAUDE.md doesn't exist**: Create it with the promoted content
