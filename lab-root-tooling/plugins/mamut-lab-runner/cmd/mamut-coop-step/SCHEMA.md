# mamut-coop-step contract

`mamut-coop-step` is the host-side boundary between n8n and the Cooperations
runtime. n8n owns form input and approval pauses. This binary owns path
validation, run-store layout, shell-safe command assembly, and `coop step`
start/resume/status calls.

The output schema mirrors `mamut-codex-phase` and adds exactly two n8n-facing
fields: `step_kind` and `approval_request`. The full Cooperations payload is
kept under `cooperations` for debugging and portfolio evidence.

## Invocation

Required:

- `--action <ACTION>`: `init`, `start`, `resume`, or `status`
- `--run-id <RUN_ID>`: `^[A-Za-z0-9-]{16,80}$`
- `--input-file <PATH>`: JSON file under `<runs-root>/<run-id>/` (`init` accepts it but does not read it)

Required for `resume` and `status`:

- `--task-id <TASK_ID>`: Cooperations task id returned by `start`

Optional:

- `--lab-root <PATH>`: default `${LAB_ROOT}`
- `--runs-root <PATH>`: default `${LAB_ROOT}/runs/mamut-lab-n8n`
- `--coop-bin <PATH>`: defaults to `$COOP_BIN`, then `workspace/platform/cooperations/coop`, then `coop`
- `--decision <VALUE>`: CLI fallback for resume; prefer input JSON
- `--note <TEXT>`: CLI fallback for resume; prefer input JSON
- `--return-to <STATE>`: CLI fallback for resume; prefer input JSON
- `--max-wallclock-secs <N>`: default `1200`
- `--version`: print version

For n8n Execute Command v1, operator text must be written to `--input-file`.
The shell command may contain only controlled values:

```text
mamut-coop-step --action <init|start|resume|status> --run-id <ID> --task-id <ID> --input-file <PATH> --lab-root <PATH> --runs-root <PATH>
```

Do not place `idea`, approval notes, target paths, credentials, or prompt text
directly in the shell command.

## Input JSON

```json
{
  "target": "workspace/product/n8n",
  "sandbox": "read-only",
  "flow": "${LAB_ROOT}/plugins/mamut-lab-runner/flows/mamut_codex_pipeline.yaml",
  "profile": "${LAB_ROOT}/plugins/mamut-lab-runner/profiles/mamut_codex.yaml",
  "policy": "${LAB_ROOT}/plugins/mamut-lab-runner/project-policies/mamut_codex.yaml",
  "capabilities": [
    "plugin:modern-c-library",
    "plugin_skill:cpp-core-guidelines:theme-safety-reviewer"
  ],
  "idea": "operator text",
  "approval": {
    "decision": "edit",
    "note": "operator approval note",
    "return_to": "plan"
  }
}
```

`sandbox` is hard-limited to `read-only` or `workspace-write`; `danger-full-access`
is rejected in v1. Targets must resolve under `workspace/`. The canonical run
root is:

```text
runs/mamut-lab-n8n/<run-id>/
  artifacts/
  logs/
  state/
  cooperations/
  generated/
```

The wrapper sets:

- `COOPERATIONS_DIR=<run-root>/cooperations`
- `COOPERATIONS_GENERATED_DIR=<run-root>/generated`

## Output JSON

Every invocation prints one JSON object to stdout:

```json
{
  "schema_version": 1,
  "ok": true,
  "replay": false,
  "run_id": "20260428T120000Z-mamut-coop",
  "phase": "start",
  "started_at": "2026-04-28T12:00:00Z",
  "ended_at": "2026-04-28T12:00:42Z",
  "duration_ms": 42000,
  "executable": "${LAB_ROOT}/workspace/platform/cooperations/coop",
  "argv_redacted": ["step", "start", "--task-file", "<run-file>"],
  "exit_code": 0,
  "model": "",
  "tokens_in": 0,
  "tokens_out": 0,
  "cost_usd_estimate": 0,
  "artifact": {
    "path": "${LAB_ROOT}/runs/mamut-lab-n8n/<run-id>/artifacts/cooperations-start.md",
    "sha256": "..."
  },
  "log": {
    "path": "${LAB_ROOT}/runs/mamut-lab-n8n/<run-id>/logs/cooperations-start.log"
  },
  "state_fragment": {
    "path": "${LAB_ROOT}/runs/mamut-lab-n8n/<run-id>/state/cooperations-start.json"
  },
  "next_phase_hint": "resume",
  "step_kind": "waiting_approval",
  "approval_request": {
    "state_id": "plan_check",
    "options": ["approve", "return-to-step", "reject"],
    "return_to": "plan"
  },
  "cooperations": {
    "schema_version": 1,
    "action": "waiting_approval",
    "task": {
      "id": "1777367384005291806"
    }
  },
  "error": null
}
```

Failures use `ok: false` and include `error.code`, `error.message`, and optional
`error.details`.

## Exit Codes

- `0`: step succeeded
- `2`: validation failed
- `4`: `coop` returned malformed JSON
- `6`: artifact/log/state IO failed
- `1`: `coop` execution failed or unexpected failure
