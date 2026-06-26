---
name: protobuf-grpc-plumbing
description: Verify that `proto/` definitions, generated stubs (Rust/Go/TS), and consuming call sites stay in sync in `mamut-diverter` (and any other proto-using subtree in this lab). Use when adding/changing a `.proto` file, regenerating stubs, or chasing a wire-contract drift bug.
allowed-tools: Read, Grep, Glob
---

# protobuf-grpc-plumbing

## What it does

`mamut-diverter` (and a handful of other places in this lab) carry
protobuf service definitions plus generated stubs in multiple
languages. The classic bug is: someone edits the `.proto`, regenerates
one language's stubs, ships, and the others drift.

This skill detects that drift without re-running codegen.

## Checks

1. **`.proto` inventory.** Find every `.proto` under the project's
   `proto/` (or equivalent) tree. Record their package + service +
   message names.
2. **Generated stub coverage.** For each `.proto`, locate generated
   files for each language the project advertises (commonly Rust under
   `crates/*-pb/`, Go under `gen/go/`, TS under `gen/ts/` or
   `frontend/src/proto/`). Mismatches:
   - proto exists but a language is missing → `concern`.
   - language has stubs but no matching proto → `blocker` (orphan
     codegen).
3. **Service / RPC parity.** For each service in the proto, confirm
   the same set of RPCs appears in each language's generated client.
   Missing RPCs in one language → `blocker`.
4. **Field-name drift.** Spot-check a handful of message field names
   between proto and generated code; they should be the canonical
   transformed form (`snake_case` proto → language-idiomatic).
5. **Wire-version markers.** If the proto package or a comment carries
   a wire version (`v1`, `v2alpha`), every generated stub references
   the same version.
6. **No hand-edited generated files.** Generated files carry a "DO NOT
   EDIT" header; if a generated file's content drifts from what the
   header advertises (e.g. uncommitted hand edits), flag it.
7. **Consumer call sites.** For each RPC, find at least one consumer.
   Orphan RPCs (defined, generated, but never called) → `nit`.

## Procedure

1. Identify the proto root (`proto/`, `protos/`, `pb/`).
2. Run a glob over `*.proto` and parse top-level `package`, `service`,
   `message`, `rpc` names.
3. For each language, locate generated dirs and grep for matching
   names.
4. Cross-reference and report.

## Output

Severities: `blocker`, `concern`, `nit`. Composition-friendly.

## Related

- `go-module-layout` — when consumer is Go.
- `rust-cargo-workspace-inspector` — when consumer is Rust.
