# Audit Targets

## Contract-heavy repos

- `workspace/systems/mamut-music-os-remote-up-21-4`
  Public C headers and Microkit service split
- `workspace/systems/pc4-microkit-studio`
  `ipc-contracts`, compositions, topology, and host-side service boundaries
- `workspace/systems/mamut-diverter-remote-up-21-4`
  `proto/`, `spec/`, firmware/services/dashboard split
- `workspace/platform/mamut-platform-remote-up-21-4`
  ADRs, lifecycle docs, authority model, transport backlog
- `workspace/systems/ekk-runtime`
  docs/proof plan vs runtime code posture

## Heuristics

- component exists but docs entrypoints never mention it
- contract files exist but no smoke or validation lane is named
- ADR or architecture docs imply a boundary that code layout no longer reflects
