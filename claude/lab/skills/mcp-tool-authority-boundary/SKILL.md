---
name: mcp-tool-authority-boundary
description: Audit each MCP tool's blast radius — what it can read, mutate, exfiltrate, or escalate — and verify the authority boundary matches the tool's documented purpose. Use when reviewing a new tool, adding a destructive capability, or before exposing a server to a less-trusted client.
allowed-tools: Read, Grep, Glob
---

# mcp-tool-authority-boundary

## What it does

Schema lint (`mcp-stdio-schema-lint`) catches malformed inputs. This
skill catches a different bug: a tool whose *implementation* reaches
outside the authority its name and description imply. Example: a tool
called `host-fingerprint` that also writes a report to disk, or a
`read-config` that follows symlinks out of the configured root.

## Checks

For each registered tool:

1. **Stated authority** — read the tool description and parameters.
   Write down what authority it claims (read-only? scoped to a path?
   network-only? local-only?).
2. **Filesystem footprint** — grep the handler for `os.Open*`, `os.Create*`,
   `os.Remove*`, `ioutil.WriteFile`, `exec.Command`. Does the set of
   paths touched match the stated authority? Are paths validated against
   a root before use? Are symlinks resolved or refused?
3. **Network footprint** — grep for `net.Dial*`, `http.*`, `tls.*`. If
   the tool is supposed to be local-only, network calls are a blocker.
   If network is allowed, is the destination set bounded by config or
   does it accept arbitrary URLs from the input?
4. **Process footprint** — `exec.*` / `os/exec`. Any process spawn is a
   significant authority claim — must be either documented in the
   description or refused.
5. **Mutation surface** — does a "read" or "list" tool actually mutate
   anything (cache write, log append, telemetry post)? If yes, either
   rename to reflect mutation or remove the side effect.
6. **Credential reach** — does the handler read environment variables,
   keychains, `~/.config/*`, or `~/.netrc`? If yes, that must be
   documented in the description.
7. **Shutdown safety** — long-running tools (>1s) honor context
   cancellation; do not leave orphan goroutines or processes.

## Procedure

1. Get the list of tools (from `mcp-stdio-schema-lint` output or by
   grepping registrations).
2. For each tool, jump to its handler and evaluate the seven checks.
3. Report mismatches between *stated* and *actual* authority.

## Output

Severities: `blocker` (authority overreach), `concern` (undocumented
side effect), `nit` (minor doc/name drift).

## Related

- `mcp-stdio-schema-lint` — companion schema-shape check.
- `mcp-server-reviewer` agent — composes both skills.
