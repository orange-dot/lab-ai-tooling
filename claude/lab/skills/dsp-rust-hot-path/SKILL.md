---
name: dsp-rust-hot-path
description: Hot-path review for DSP blocks in Rust — borrow/alloc-free audio callbacks, no unbounded loops, no syscalls, no atomics with default ordering. Use on engine/DSP crates in mamut-sint-sw, pc4-microkit-studio audio_capture, or any audio render/output engine in mamut-music-os.
allowed-tools: Read, Grep, Glob
---

# dsp-rust-hot-path

## What it does

Audit an audio callback or DSP block for the discipline any real-time
audio path demands.

## Hot-path rules

1. **No allocation.** No `Vec::push` that can grow, no `String::new`,
   no boxed errors, no `Arc::new`. Allocation is a blocking syscall
   disguised.
2. **No syscalls.** No logging, no file IO, no time::Instant::now
   inside the tightest inner loop (unless monotonic + rdtsc-backed
   and budgeted).
3. **No unbounded loops.** Every loop has a compile-time or
   configured-at-startup upper bound.
4. **No locks.** No `Mutex`, no `RwLock` on the audio thread. Use
   SPSC/MPSC lock-free rings or seqlock-style one-writer structures.
5. **Atomic ordering is explicit.** No `Ordering::SeqCst` by default
   — pick the weakest ordering that is provably sufficient.
6. **Branches are predictable.** Hot paths avoid data-dependent
   branches that defeat branch prediction.
7. **No panics.** Audio callbacks must not `unwrap()`, `expect()`, or
   `panic!()`. Errors surface through a diagnostic channel, not by
   unwinding the audio thread.
8. **No `dbg!`, `println!`, or `eprintln!`** in release-shaped paths.

## In-lab targets

- `workspace/systems/mamut-sint-sw-remote-up-21-4/crates/` — engine and DSP.
- `workspace/systems/mamut-music-os-remote-up-21-4/components/render_engine/` and `output_engine/`.
- `workspace/systems/pc4-microkit-studio` — audio_capture
  is authority-isolated but its internal decomposition is intentionally
  relaxed; this skill still applies inside that boundary.

## Procedure

1. Identify the audio-callback entry (process / render / run block).
2. Walk every call it transitively reaches within the crate.
3. Apply the eight rules above; cite violations by file:line.
4. Separate `blocker` (would jitter or underrun on a real device) from
   `concern` (would only bite under load).

## Related

- `dsp-rust-hot-path-reviewer` agent — composes this skill into a
  broader audio-path verdict.
- `sel4-rust-execution-optimizer` (existing global agent) — escalate
  for Microkit-adjacent reshaping.
- `rust-systems-implementer` (global) — for writing the fix.
