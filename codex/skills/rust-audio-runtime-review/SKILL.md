---
name: rust-audio-runtime-review
description: Use when reviewing the Rust audio runtime family in this lab, especially DSP/runtime crates, patch/schema layers, realtime boundaries, transport freeze posture, and playback smoke expectations.
---

# Rust Audio Runtime Review

## Overview

This skill reviews the Rust-heavy audio repos for DSP/runtime boundaries, patch truth, transport posture, and realtime safety. Use it on `mamut-sint-sw`, `pc4-microkit-studio`, and adjacent host-side audio control surfaces.

## Review Workflow

1. Identify the realtime path first: render, engine, transport, capture, or playback.
2. Identify which crates are contract crates versus runtime crates.
3. Check whether patch/schema truth and identity truth live in one canonical place.
4. Treat frozen transport architecture as a deliberate boundary, not as unfinished cleanup.
5. Use the repo's smoke path before claiming runtime integrity.

## Flag These Risks

- DSP logic leaking into UI/control crates
- patch schema drift across crates or assets
- hidden allocation or blocking behavior on critical runtime paths
- transport changes that ignore the stated freeze or authority boundary
- smoke claims that depend on absent hardware without saying so

## References

- [audio-review-targets.md](references/audio-review-targets.md)
