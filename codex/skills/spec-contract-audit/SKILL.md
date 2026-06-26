---
name: spec-contract-audit
description: Use when docs, ADRs, headers, proto files, schemas, manifests, or public contract files may have drifted from implementation in a lab repo, especially in systems, platform, and mixed-stack repos.
---

# Spec Contract Audit

## Overview

This skill audits explicit contracts and the docs around them. Use it before or after changes to `include/`, `proto/`, `spec/`, `docs/adrs/`, topology manifests, or public schema files.

## Workflow

1. Identify the contract surface: headers, proto, TOML, JSON/YAML schema, ADR, or README contract text.
2. Identify the implementation buckets that should reflect that surface: `components/`, `crates/`, `services/`, `cmd/`, or equivalent.
3. Check the main docs entrypoints for component coverage and smoke-path truthfulness.
4. Use the `contract-drift-auditor` plugin for a first pass, then do manual review on high-signal findings.
5. Separate documentation freshness problems from genuine contract-break risks.

## Best Targets

- `workspace/systems/mamut-music-os-remote-up-21-4`
- `workspace/systems/pc4-microkit-studio`
- `workspace/systems/mamut-diverter-remote-up-21-4`
- `workspace/platform/mamut-platform-remote-up-21-4`
- `workspace/systems/ekk-runtime`

## References

- [audit-targets.md](references/audit-targets.md)
