---
name: mcp-stdio-schema-lint
description: Lint MCP tool schemas exposed by a stdio MCP server in this lab — names, descriptions, input schemas, and result envelopes. Use when reviewing a new tool registration or auditing an existing one in a Go/Rust stdio MCP server in the lab.
allowed-tools: Read, Grep, Glob
---

# mcp-stdio-schema-lint

## What it does

Stdio MCP servers in this lab register tools with name, description,
and a JSON Schema for inputs. This skill audits each tool registration
for schema hygiene without running the server.

## Checks

1. **Tool name** — kebab-case, prefixed with the server's domain (e.g.
   `recon-host-fingerprint` not `fingerprint`). No collisions across
   tools in the same server.
2. **Description** — present, full sentence, says what the tool *does*
   and what authority it needs. No marketing language. No "internal" or
   "experimental" without a disposition.
3. **Input schema** — every parameter has `type`, `description`, and
   either `required: true` or a default. No untyped `any` /
   `additionalProperties: true` at the top level.
4. **Bounded inputs** — string parameters that name hosts/paths/IDs
   have a `pattern` or `enum`. Integer parameters have `minimum` and
   `maximum`.
5. **Result envelope** — every tool returns either a structured
   content array or an explicit error envelope. No raw stdout dumps.
6. **No silent secrets** — schema does not accept tokens, keys, or
   credentials as parameters; those come from the server's environment
   or a vetted credential store.
7. **Versioning** — if the schema has changed, the server's manifest or
   `tools/list` response carries a version bump.

## Procedure

1. Locate tool registration sites (commonly `internal/mcp/tools.go`,
   `internal/mcp/server.go`, or per-tool files under `internal/mcp/`).
2. For each `RegisterTool(...)` / equivalent, evaluate the seven rules
   above.
3. Report findings as `[SEVERITY] rule — file:line`.

## Output

Severities: `blocker`, `concern`, `nit`. Composition-friendly.

## Related

- `mcp-tool-authority-boundary` — companion authority/blast-radius
  check for each tool.
- `mcp-server-reviewer` agent — composes both skills into a verdict.
