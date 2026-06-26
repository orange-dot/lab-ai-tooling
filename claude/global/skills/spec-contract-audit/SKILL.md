---
name: spec-contract-audit
description: Audit explicit contract surfaces — public headers, proto files, TOML/JSON/YAML schemas, ADRs, topology manifests, README contract text — against implementation in lab repos (mamut-music-os, pc4-microkit-studio, mamut-diverter, mamut-platform, ekk-runtime). Use whenever docs, ADRs, specs, or schemas may have drifted from code, before or after changing include/, proto/, spec/, or docs/adrs/, or when the user asks whether a contract file still reflects reality.
allowed-tools: Read, Grep, Glob, Bash
---

# Spec Contract Audit

## Overview

This skill audits explicit contracts and the docs around them. Use it before or after changes to `include/`, `proto/`, `spec/`, `docs/adrs/`, topology manifests, or public schema files.

The lab root is `${LAB_ROOT}/`; all `workspace/` and `plugins/` paths in this skill and its references are relative to it.

## Workflow

1. Identify the contract surface: headers, proto, TOML, JSON/YAML schema, ADR, or README contract text.
2. Identify the implementation buckets that should reflect that surface: `components/`, `crates/`, `services/`, `cmd/`, or equivalent.
3. Check the main docs entrypoints for component coverage and smoke-path truthfulness.
4. Use the `plugins/contract-drift-auditor` tooling for a first pass, then do manual review on high-signal findings.
5. Separate documentation freshness problems from genuine contract-break risks.

## Best Targets

- `workspace/systems/mamut-music-os-remote-up-21-4`
- `workspace/systems/pc4-microkit-studio`
- `workspace/systems/mamut-diverter-remote-up-21-4`
- `workspace/platform/mamut-platform-remote-up-21-4`
- `workspace/systems/ekk-runtime`

## References

- [audit-targets.md](references/audit-targets.md)

## Related

- Lab-local skills `protobuf-grpc-plumbing` (proto ↔ generated stubs ↔ call
  sites in mamut-diverter), `toml-patch-schema` (mamut-sint-sw patch files),
  and `lionsos-composition-catalog` (pc4-microkit-studio `ipc-contracts`)
  are the specialized drills for individual contract surfaces this audit
  flags.
