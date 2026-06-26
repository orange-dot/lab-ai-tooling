---
name: sel4-microkit-systems-review
description: Use when reviewing the trusted-core repos in this lab, especially seL4, Microkit, LionsOS, typed service boundaries, system composition, smoke truthfulness, and proof posture.
---

# seL4 Microkit Systems Review

## Overview

This skill reviews trusted-core systems with emphasis on authority boundaries, typed interfaces, system composition, and honest validation claims. Use it for `mamut-os`, `mamut-music-os`, `lionsos-cnc-control-v2`, `pc4-microkit-studio`, and adjacent repos.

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
