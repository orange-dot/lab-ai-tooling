# .ai/ — Agent Collaboration Directory

This directory enables context transfer between AI coding agents (Claude Code, Codex CLI, etc.) working on the same project.

## Files

| File | Purpose | Git? |
|------|---------|------|
| `conventions.md` | Shared coding conventions all agents follow | Yes |
| `decisions.log` | Append-only log of architectural decisions | Yes |
| `handoff.yml` | Latest agent-to-agent context transfer | No (ephemeral) |
| `README.md` | This file | Yes |

## For AI Agents

If you are an AI agent starting work on this project:

1. Read `handoff.yml` — it contains context from the last agent session
2. Read `conventions.md` — it contains rules you must follow
3. Read `decisions.log` (last 5 entries) — it explains recent choices
4. When you finish, write a new `handoff.yml` with your context

## handoff.yml Format

YAML frontmatter with fields: `from`, `timestamp`, `session_summary`, `done`, `decisions`, `next_steps`, `warnings`, `key_files`, `context_for_next_agent`. See existing file for structure.
