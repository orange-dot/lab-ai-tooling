---
name: rust-audio-runtime-review
description: Review the Rust audio runtime family in the lab — mamut-sint-sw (mamut-dsp, mamut-engine, mamut-patch), pc4-microkit-studio (audio-capture, pc4-transport, ipc-contracts), audio-runtime-lab, dasp — for DSP/runtime boundaries, patch/schema truth, transport freeze posture, realtime safety, and playback smoke expectations. Use whenever the user asks to review or change audio runtime crates, engine or DSP code, patch/schema layers, transport posture, or playback claims in these repos, even if they only name a single crate.
allowed-tools: Read, Grep, Glob, Bash
---

# Rust Audio Runtime Review

## Overview

This skill reviews the Rust-heavy audio repos for DSP/runtime boundaries, patch truth, transport posture, and realtime safety. Use it on `mamut-sint-sw`, `pc4-microkit-studio`, and adjacent host-side audio control surfaces.

The lab root is `${LAB_ROOT}/`; all `workspace/` paths in this skill and its references are relative to it.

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

## Related

- Lab-local skill `dsp-rust-hot-path` (in the lab's `.claude/skills/`) is the
  narrow audit of a single audio callback — alloc/lock/syscall discipline
  inside the hot loop. Use it when the question is one callback's realtime
  safety; use this skill when the question is the runtime family's
  boundaries, patch truth, or transport posture.
- Lab-local skill `toml-patch-schema` validates factory patches against the
  `mamut-patch` crate schema when the finding is patch-file drift.
