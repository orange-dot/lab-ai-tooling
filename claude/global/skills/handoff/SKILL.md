# /handoff — Agent-to-Agent Context Transfer

## Description
Generates a structured handoff file so another AI agent (Codex CLI, Claude Code, etc.) can continue work with full context. Creates `.ai/` directory in the project root if it doesn't exist.

## Instructions

When the user invokes `/handoff`, follow this procedure:

### 1. Parse Arguments

- `/handoff` → write handoff from current session
- `/handoff read` → read and ingest existing handoff (see Section 8)
- `/handoff to codex` or `/handoff to claude` → customize framing for target agent
- `/handoff --dry` → show what would be written, don't write

### 2. Ensure .ai/ Directory Exists

Check for `.ai/` in the project root (nearest git root, or CWD if no git).
If missing, create:
```
.ai/
├── conventions.md    # copy from ~/.claude/skills/handoff/templates/
├── decisions.log     # copy from ~/.claude/skills/handoff/templates/
└── handoff.yml       # will be written now
```

If `.ai/` exists, only write/overwrite `handoff.yml`.

### 3. Gather Context

Analyze the current session to extract:

**a) What was done** — list of concrete changes made:
- Files created, modified, deleted
- Features implemented, bugs fixed
- Tests added or modified
- Use `git diff` and `git log` if available for accuracy

**b) What was decided** — architectural/design decisions:
- Choices made between alternatives (and why)
- Conventions established
- Trade-offs accepted

**c) What's next** — remaining work:
- Unfinished tasks from the session
- Known issues discovered but not fixed
- Suggested next steps in priority order

**d) Warnings** — things the next agent must know:
- Broken tests and why
- Temporary hacks that need cleanup
- Files in an intermediate state
- Dependencies or environment requirements

**e) Key files** — most relevant files for context:
- Files that were the focus of work
- Files the next agent should read first

### 4. Write handoff.yml

Write to `.ai/handoff.yml` with this format:

```yaml
---
from: claude-code  # or codex, or other
timestamp: 2026-03-31T15:30:00
session_summary: "one-line summary of what this session accomplished"
project_root: /absolute/path

done:
  - "extracted token validation into auth/validate.rs"
  - "added integration tests for Redis session store"
  - "fixed N+1 query in user listing endpoint"

decisions:
  - what: "Redis for session storage instead of JWT"
    why: "need server-side revocation, JWT can't do that"
    alternatives_considered: ["JWT with blacklist", "database sessions"]
  - what: "split auth middleware into validate + authorize"
    why: "single responsibility, easier to test individually"

next_steps:
  - priority: high
    task: "migrate session store from in-memory to Redis"
    context: "Redis client is configured, schema is in docs/session.md"
  - priority: medium
    task: "update API routes to use new auth middleware"
    context: "routes in src/api/mod.rs, 12 endpoints need updating"

warnings:
  - "integration test test_session_expiry is RED — needs Redis running locally"
  - "src/auth/mod.rs has a TODO on line 47 — temporary unwrap, needs error handling"

key_files:
  - path: "src/auth/validate.rs"
    role: "new token validation logic, entry point for auth"
  - path: "src/auth/session.rs"
    role: "session store trait + Redis impl (partial)"
  - path: "tests/integration/auth_test.rs"
    role: "integration tests, some red"

context_for_next_agent: |
  The auth system is mid-refactor. Old middleware in src/middleware/auth.rs
  still works but is deprecated. New code is in src/auth/. Don't modify the
  old middleware — it'll be deleted once migration is complete.
---
```

### 5. Append to decisions.log

If any decisions were made in this session, append them to `.ai/decisions.log`:

```yaml
---
date: 2026-03-31
agent: claude-code
decisions:
  - what: "Redis for session storage"
    why: "need server-side revocation"
---
```

### 6. Confirm to User

Show a brief summary:
```
Handoff written to .ai/handoff.yml
- 3 completed items
- 2 decisions logged
- 2 next steps queued
- 1 warning flagged

Next agent should: read .ai/handoff.yml and start with "migrate session store to Redis"
```

### 7. Suggest .gitignore

If `.ai/handoff.yml` is not in `.gitignore`, suggest adding it (handoffs are ephemeral, decisions.log and conventions.md should be committed).

### 8. Reading a Handoff (/handoff read)

When the user says `/handoff read` or "read the handoff" or you detect `.ai/handoff.yml` exists and this seems like a new session:

1. Read `.ai/handoff.yml`
2. Read `.ai/conventions.md` if it exists
3. Read `.ai/decisions.log` if it exists (last 5 entries)
4. Summarize to the user:
   - What the previous agent did
   - What's next
   - Any warnings
5. Read the `key_files` listed in the handoff to build context
6. Ask: "Continue with the next steps, or do you have something else in mind?"

### Edge Cases

- **No session context**: If invoked at start of session with no work done, warn and ask if they want to write a manual handoff
- **No git**: Still works, just can't diff. Gather context from conversation only.
- **Multiple agents**: handoff.yml always reflects the LAST handoff. decisions.log has the full history.
- **Target agent framing**: If `/handoff to codex`, add a `target_agent: codex` field and frame `context_for_next_agent` accordingly (e.g., reference codex.md conventions)
