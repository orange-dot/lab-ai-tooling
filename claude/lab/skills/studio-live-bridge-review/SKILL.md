---
name: studio-live-bridge-review
description: Evaluate a design change or proposal against the mamut-platform authority model — Linux is the shell, seL4/LionsOS owns trust. Use when reviewing architecture decisions, new components, or proposed interfaces in mamut-platform, mamut-music-os, or pc4-microkit-studio.
allowed-tools: Read, Grep, Glob
---

# studio-live-bridge-review

## What it does

Applies the **trusted performance platform** thesis from
`workspace/platform/mamut-platform-remote-up-21-4/docs/` to a specific
change. Core rule (from `PLATFORM_THESIS.md` + `AUTHORITY_MODEL.md` +
`HOST_BOUNDARY.md`):

> Do not let the Linux shell become the accidental owner of musical truth,
> runtime truth, or device truth. The shell may assist, author, adapt,
> inspect, and prepare. The trusted core must still decide, apply, and
> report.

## Authoritative documents (read these first)

Located under `workspace/platform/mamut-platform-remote-up-21-4/docs/`:

1. `PLATFORM_THESIS.md`
2. `ARCHITECTURE.md`
3. `AUTHORITY_MODEL.md`
4. `LIFECYCLE.md`
5. `HOST_BOUNDARY.md`
6. `SESSION_BRIDGE.md`
7. `PRODUCT_WEDGE.md`
8. `C_RUST_BOUNDARY.md`
9. `MTR_C_API.md`

The numbered reading order in the repo README is load-bearing — respect
it when citing docs.

## Review checklist

For each proposal under review, answer:

1. **Authority placement** — does the change add musical/runtime/device
   truth to the Linux shell? If yes, it violates the core rule.
2. **Decision vs. assistance** — does the shell *decide* something
   trusted, or merely prepare/inspect/adapt?
3. **Lifecycle ownership** — who owns session start, freeze, resume,
   fault/degrade? These must stay in the protected stack.
4. **Observability, not control** — the shell may *observe* state;
   it must not silently override it.
5. **Determinism and timing** — does the change preserve deterministic
   state and stable recall? Does it introduce a jitter source?
6. **Wedge alignment** — does the change advance the studio-live bridge
   as a **trust wedge**, or does it drift into creative-tools territory?
7. **ADR discipline** — if the change is structural, does it require an
   ADR under `docs/adrs/`? Reference `adr-workflow` skill.

## Output shape

A short verdict per proposal:

- **STATUS**: aligned / at-risk / violates
- **Rule(s) invoked**: cite by section of `AUTHORITY_MODEL.md` /
  `HOST_BOUNDARY.md`
- **Evidence**: file:line in the proposed change
- **Suggested reshape**: what would make it aligned, if anything

## Related

- `microkit-system-description` — companion for Microkit `.system` XML.
- `lionsos-component-wiring` — companion for LionsOS component Makefiles.
- `adr-workflow` — if the change warrants an ADR.
- `mamut-program-map` — to resolve repos and vocabulary first.
