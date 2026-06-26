# Proof Lanes

## `workspace/systems/ekk-runtime`

- Smoke: CMake build + `ctest`
- Formal lane: Isabelle/AutoCorres session under `docs/isabelle/`
- Key posture: narrow but real proof slice; explicit hardening and parseability gaps are tracked in docs

## Archive-only: `archives/neuro-simbolic-main.zip`

- Smoke: `bash scripts/smoke.sh`
- Formal lane: Lean validation under `validation/`
- Key posture: research-first repo with runnable Go engine and a distinct proof track that is not yet the default reproducible environment
- Current posture: not extracted on this machine; rehydrate before making fresh smoke or proof claims

## Review rule

Never merge smoke success and theorem readiness into one claim. They are separate evidence lanes unless the repo proves they are unified.
