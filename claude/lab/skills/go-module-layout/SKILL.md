---
name: go-module-layout
description: Validate Go module layout (`cmd/`, `internal/`, `pkg/`), error-wrapping idioms, table-driven tests, context.Context discipline, and goroutine ownership. Use when reviewing or authoring Go code in cooperations or superplane.
allowed-tools: Read, Grep, Glob, Bash
---

# go-module-layout

## What it does

Applies the standard Go conventions for this lab's Go projects:

- `cmd/` for main entrypoints; `internal/` for package-private code;
  `pkg/` for public reusable packages.
- Error handling: always check errors, wrap with context using
  `fmt.Errorf("context: %w", err)`.
- Prefer table-driven tests with subtests (`t.Run(name, ...)`).
- Package names: single lowercase word, no underscores.
- Interfaces: define where used, not where implemented.

And the broader lab context for Go projects:

| Repo | Entry | Notes |
|---|---|---|
| `workspace/platform/cooperations` | `cmd/coop` | Codex-CLI orchestrator with Bubble Tea TUI. |
| `workspace/platform/superplane-remote-up-21-4` | `cmd/` | Go + TS/React + Ruby + Postgres. |

## Checks

1. Package boundary: no `internal/` import from outside the module.
2. `cmd/*` packages are `main` and thin — business logic lives in
   `internal/` or `pkg/`.
3. Error wrapping: every returned error includes context unless it is
   a root sentinel.
4. `context.Context` is the first parameter of any exported function
   that does IO, and propagates through to the IO call.
5. Goroutine ownership: every `go` statement has a clear shutdown
   path (context, channel, or `sync.WaitGroup`).
6. No `panic()` outside truly-unrecoverable programmer-error sites.
7. Tests live in `*_test.go` alongside code; use subtests.

## Procedure

1. Read `go.mod` and the package graph.
2. Run the checks above against the target directory.
3. Cite violations by file:line.

## Related

- `go-systems-reviewer` agent — broader systems-level review.
- `sel4-integrated-systems-reviewer` is **not** applicable to Go code
  in this lab; do not call it.
