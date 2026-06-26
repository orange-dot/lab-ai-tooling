---
name: sel4-microkit-systems-review
description: Review the trusted-core repos in the lab — mamut-os, mamut-music-os, pc4-microkit-studio, trusted-session-runtime, ekk-runtime — for authority boundaries, typed service contracts, system composition, smoke truthfulness, and proof posture. Use whenever the user asks for a seL4, Microkit, or LionsOS review, questions who owns lifecycle/transport/state/timing/output, or wants docs claims checked against the actual executable proof path, even if they only name the repo.
allowed-tools: Read, Grep, Glob, Bash
---

# seL4 Microkit Systems Review

## Overview

This skill reviews trusted-core systems with emphasis on authority boundaries, typed interfaces, system composition, and honest validation claims. Use it for `mamut-os`, `mamut-music-os`, `lionsos-cnc-control-v2`, `pc4-microkit-studio`, and adjacent repos.

The lab root is `${LAB_ROOT}/`; all `workspace/` paths in this skill and its references are relative to it.

## Review Lens

1. Identify the authority model first: who owns lifecycle, transport, state, timing, and output.
2. Separate host tooling from trusted runtime ownership.
3. Check whether contracts are explicit in headers, manifests, topology, or typed service splits.
4. Compare smoke claims against the repo's actual executable proof path.
5. Flag places where docs overclaim beyond the current proof surface.

## What To Surface

- missing or blurred authority boundaries
- undocumented service ownership
- runtime claims that exceed smoke evidence
- typed interface drift between docs and code
- host-side tooling quietly taking ownership that should stay in the trusted core

## References

- [trusted-core-targets.md](references/trusted-core-targets.md)

## Related

- Lab-local skills `microkit-system-description` (.system XML lint),
  `lionsos-component-wiring`, `sddf-driver-shape`, and
  `studio-live-bridge-review` (mamut-platform authority model) go deeper on
  individual artifacts this review surfaces.
- The global `sel4-*` subagents (`sel4-systems-reviewer`,
  `sel4-rust-systems-reviewer`, `sel4-integrated-systems-reviewer`, and the
  single-file/optimizer variants) handle rigorous code-level review when
  the user asks to delegate; this skill is the repo-level lens.
