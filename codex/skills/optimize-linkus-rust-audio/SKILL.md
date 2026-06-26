---
name: optimize-linkus-rust-audio
description: Diagnose and optimize Rust audio code for Linkus or similar real-time calling clients. Use when Codex needs to investigate crackling, underruns, latency spikes, drift, echo-path regressions, high CPU, memory churn, device-switch bugs, resampler or mixer overhead, callback lock contention, or other performance issues in Rust capture/playback pipelines, WebRTC/SIP audio paths, or CPAL-based audio backends.
---

# Optimize Linkus Rust Audio

Treat Linkus audio work as a real-time systems problem. Prefer measured fixes over general cleanup, and keep callback-thread changes allocation-free, lock-free, and easy to verify.

## Quick Start

1. Reproduce the issue under realistic load: active call, mute/unmute, device switch, packet jitter, UI activity, and debug logging state.
2. Map the full path before editing: input device -> capture callback -> queue/ring buffer -> DSP/resample/AEC/AGC -> codec/jitter buffer -> mixer -> output callback.
3. Mark the hard real-time boundaries. Audio callbacks and device-thread wakeups are the first places to audit.
4. Instrument before optimizing: callback duration, queue depth, buffer occupancy, dropped frames, packet timing, lock wait time, allocation count, and CPU per stage.
5. Apply the smallest change that removes the measured bottleneck, then re-run the same scenario.

## Workflow

### 1. Triage the symptom

Classify the failure before touching code:

- Crackle, pops, or gaps: expect underruns, overruns, blocking, or format conversion overhead.
- High end-to-end latency: expect oversized buffers, long codec frames, or queue buildup.
- CPU spikes during calls: expect resampler, mixer, echo canceller, logging, or per-frame allocation cost.
- Regressions on device change: expect teardown/reinit races, stale handles, or control-plane work leaking into callbacks.
- Drift or desync: expect mismatched clock domains, bad timestamping, or unbounded jitter-buffer growth.

### 2. Find the hot path

Search the Linkus codebase for the audio boundary first:

```bash
rg -n "cpal|rodio|webrtc|opus|resampl|ringbuf|callback|capture|playback|device|mic|speaker|jitter" .
```

Prioritize code that runs once per audio frame or once per callback. Treat the following as suspects until measured otherwise:

- `Mutex`, `RwLock`, `Condvar`, or blocking channels inside callbacks
- `Vec` growth, `collect`, `to_vec`, format conversion, or cloning per frame
- logging, tracing, file IO, or syscalls on the callback thread
- resampler creation, codec reconfiguration, or device queries during steady-state playback

### 3. Fix the real-time boundary first

Use these rules aggressively:

- Move control-plane work out of callbacks.
- Replace blocking queues with bounded SPSC ring buffers when ownership is simple.
- Preallocate scratch buffers and reuse them.
- Keep frame sizes fixed where the DSP stack expects them.
- Convert sample formats once, not at multiple stages.
- Swap configuration atomically instead of taking locks in the audio thread.

Read [rust-audio-patterns.md](${HOME}/.codex/skills/optimize-linkus-rust-audio/references/rust-audio-patterns.md) when you need concrete patch patterns or backend-specific checks.

### 4. Verify the actual win

Do not stop at "sounds better on my machine." Verify:

- callback time stays well below the device period
- no xruns or dropped frames appear in the reproduced scenario
- queue depth stays bounded instead of drifting upward
- CPU improves in call-active and idle-in-call states
- device switch, mute/unmute, and reconnect still work

## Operating Rules

- Prefer `Instant`-based timing or tracing spans over guesswork.
- Separate capture, network, DSP, and playback metrics so one slow stage is obvious.
- Keep fixes local first; only redesign the pipeline when measurements show structural pressure.
- If a "cleanup" patch changes timing, treat it as a performance change and re-measure.
- If Linkus uses platform backends directly, verify backend-specific buffer sizing and wakeup behavior before changing DSP code.

## Typical Requests

- "Find why Linkus crackles when the UI is busy."
- "Remove allocations from this Rust output callback."
- "Reduce call audio latency without increasing underruns."
- "Profile the resampler and mixer path in this Linkus audio module."
