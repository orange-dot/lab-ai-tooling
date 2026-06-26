# Rust Audio Patterns

Use this reference when the main skill identifies a hot path and you need a concrete optimization pattern.

## Search Targets

Run targeted searches before editing:

```bash
rg -n "Mutex|RwLock|Condvar|mpsc|crossbeam|ringbuf|Vec::new|push\\(|extend\\(|collect\\(|clone\\(|to_vec\\(|println!|tracing::|log::" .
rg -n "cpal|rodio|webrtc|opus|resampl|aec|agc|ns|jitter|callback" .
```

## Priority Fixes

### 1. Remove blocking from callbacks

Bad signs:

- `Mutex` lock around shared state on the capture or playback callback
- `recv`, `send`, `join`, `sleep`, or condition waiting in callback code

Prefer:

- SPSC ring buffers for audio frames
- atomics or `ArcSwap`-style config handoff for small control values
- one-way "latest config" snapshots outside the callback

### 2. Remove allocations from steady-state audio work

Bad signs:

- `Vec::with_capacity` or `Vec::new` inside every frame
- cloning PCM buffers or packets between each stage
- creating resamplers, encoders, or scratch structs repeatedly

Prefer:

- preallocated scratch buffers
- reusable codec and resampler state
- in-place transforms where APIs allow it

### 3. Normalize frame sizes

VoIP stacks usually behave better with fixed-size audio frames.

- Keep capture, DSP, codec, and playback frame sizes aligned when possible.
- If AEC/AGC/NS uses 10 ms frames, do not feed it arbitrary chunk sizes.
- If Opus packetization changes, re-measure both latency and CPU.

### 4. Stop doing work twice

Common waste:

- sample format conversion at more than one boundary
- remixing or resampling both before and after the jitter buffer
- copying PCM into intermediate vectors before the mixer

Prefer:

- one canonical internal sample format
- one clear resample boundary
- fewer queue hops between capture and playback

### 5. Keep logging off the real-time path

Even "light" tracing can cause wakeup jitter under load.

Prefer:

- counters and histograms updated with atomics
- sampled logging outside callbacks
- debug builds that can disable heavy instrumentation cleanly

## Backend Checks

### CPAL

- Inspect supported configs once during setup, not in steady state.
- Keep callback bodies minimal and move policy decisions elsewhere.
- Re-measure after changing requested buffer sizes because the backend may clamp them.

### WebRTC / SIP path

- Separate network jitter from device underruns in metrics.
- Check whether decode, PLC, jitter buffer, and AEC work is accidentally serialized on one thread.
- Verify packet-loss handling does not allocate or resize buffers excessively.

### Platform devices

- Treat device-switch code as control plane. Avoid teardown logic from callback-owned state.
- Verify one backend at a time: WASAPI, CoreAudio, ALSA, PulseAudio, PipeWire all behave differently.

## Verification Checklist

- Compare callback duration against device period before and after the patch.
- Check xrun or drop counters for the exact failing scenario.
- Re-test mute, hold, reconnect, and device switch.
- Verify no new latency buildup appears after 5-10 minutes of steady call time.
- Keep one benchmark or trace artifact with the patch so the change is defensible.
