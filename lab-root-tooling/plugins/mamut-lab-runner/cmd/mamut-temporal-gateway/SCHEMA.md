# mamut-temporal-gateway contract

`mamut-temporal-gateway` is the typed boundary between n8n and a
Temporal-backed run. n8n owns forms, approvals, waits, and final presentation.
The gateway owns request validation, target/path policy, run-store layout,
Temporal workflow start/query/signal/cancel calls, and n8n-friendly status
payloads.

V1 is a read-only Temporal-backed OSS contribution slice. The HTTP/CLI
contract, run-store writes, worker mode, workflow definition, approval signal,
status queries, and `oss-contrib-phase` activity wrapper are implemented. The
worker shells out through argv and keeps `oss-contrib-phase` in `--dry-run`
mode for this slice.

## Invocation

Modes:

- `--mode server`: start the HTTP gateway.
- `--mode worker`: start the Temporal worker.
- `--mode start`: create a run from `--input-file`.
- `--mode status`: print a run status.
- `--mode signal-approval`: persist an approval decision for a run.
- `--mode cancel`: mark a run as cancellation requested.

Required for CLI modes:

- `--run-id <RUN_ID>` for `status`, `signal-approval`, and `cancel`.
- `--input-file <PATH>` for `start`; JSON input must live under `--runs-root`.
- `--approval-file <PATH>` or `--decision <VALUE>` for `signal-approval`.

Optional:

- `--listen <ADDR>`: HTTP listen address for `server`; default `127.0.0.1:8787`.
- `--runs-root <PATH>`: default `${LAB_ROOT}/runs/mamut-lab-temporal`.
- `--lab-root <PATH>`: default `${LAB_ROOT}`.
- `--run-id <RUN_ID>` for `start`; generated when omitted.
- `--temporal-address <ADDR>`: default `127.0.0.1:7233`.
- `--namespace <NAME>`: default `default`.
- `--task-queue <NAME>`: default `mamut-temporal-gateway`.
- `--oss-contrib-phase-bin <PATH>`: default
  `${LAB_ROOT}/plugins/mamut-lab-runner/bin/oss-contrib-phase`.
- `--connect-temporal`: start/query/signal/cancel real Temporal workflows.
- `--dry-run`: accepted for contract parity; worker activity calls are
  dry-run/read-only in V1.
- `--version`: print version.

Without `--connect-temporal`, `start`, `status`, `signal-approval`, and
`cancel` operate only on the local run store and return `temporal.connected:
false`. With `--connect-temporal`, `start` calls Temporal, `status` queries the
workflow, `signal-approval` sends `ApprovalDecisionSignal`, and `cancel` sends
`CancelRequestedSignal`. V1 cancel is graceful at approval waits: the workflow
records `cancel_requested` instead of using a force-cancel request.

## HTTP API

```text
POST /runs
GET  /runs/{run_id}
POST /runs/{run_id}/signals/approval
POST /runs/{run_id}/cancel
GET  /runs/{run_id}/artifacts
```

## `POST /runs` Input

```json
{
  "schema_version": 1,
  "run_id": "20260428T120000Z-temporal-oss",
  "run_kind": "oss_contrib",
  "target": "workspace/platform/temporal",
  "policy": "temporal",
  "sandbox": "read-only",
  "implement_sandbox": "workspace-write",
  "idea": "Find and prepare a small Temporal issue contribution",
  "approval_policy": "human_required",
  "capabilities": [
    "plugin:github",
    "plugin:go-library"
  ],
  "dry_run": true,
  "connect_temporal": true
}
```

Defaults:

- `run_kind`: `oss_contrib`
- `policy`: `temporal`
- `target`: `workspace/platform/temporal`
- `sandbox`: `read-only`
- `approval_policy`: `human_required`
- `dry_run`: `true`

Validation:

- `run_id` must match `^[A-Za-z0-9-]{16,80}$` when supplied.
- `run_kind` must be `oss_contrib` for V1.
- `sandbox` must be `read-only` or `workspace-write`; `danger-full-access` is rejected.
- `target` must resolve under `workspace/`.
- Operator text stays in JSON input; it is never placed in shell command strings.

## Approval Signal Input

```json
{
  "schema_version": 1,
  "state_id": "plan_approval_wait",
  "decision": "approve",
  "note": "Looks good. Keep the first PR narrow.",
  "return_to": ""
}
```

Allowed decisions:

- `approve`
- `return-to-step`
- `reject`

The UI may label `return-to-step` as "edit", but the gateway stores the
canonical decision.

## Status Output

Every HTTP response and CLI mode prints one JSON object:

```json
{
  "schema_version": 1,
  "ok": true,
  "replay": false,
  "run_id": "20260428T120000Z-temporal-oss",
  "run_kind": "oss_contrib",
  "status": "created",
  "current_phase": "gateway_created",
  "temporal": {
    "connected": true,
    "namespace": "default",
    "workflow_id": "mamut-oss-contrib-20260428T120000Z-temporal-oss",
    "run_id": "temporal-run-id"
  },
  "approval_request": null,
  "artifact": {
    "path": "${LAB_ROOT}/runs/mamut-lab-temporal/<run-id>/artifacts/gateway-start.md",
    "sha256": "..."
  },
  "artifacts": [
    {
      "path": "${LAB_ROOT}/runs/mamut-lab-temporal/<run-id>/artifacts/gateway-start.md",
      "sha256": "..."
    }
  ],
  "paths": {
    "run_dir": "${LAB_ROOT}/runs/mamut-lab-temporal/<run-id>",
    "input": "${LAB_ROOT}/runs/mamut-lab-temporal/<run-id>/input.json",
    "temporal": "${LAB_ROOT}/runs/mamut-lab-temporal/<run-id>/temporal.json",
    "state": "${LAB_ROOT}/runs/mamut-lab-temporal/<run-id>/state/status.json"
  },
  "error": null
}
```

Failures use `ok: false` and include `error.code`, `error.message`, and optional
`error.details`.

## Run Store

```text
runs/mamut-lab-temporal/<run-id>/
  input.json
  temporal.json
  artifacts/
    gateway-start.md
  logs/
  prompts/
  state/
    status.json
  approvals/
    <timestamp>-<state-id>.json
  reports/
```

## Exit Codes

- `0`: command succeeded
- `2`: validation failed
- `3`: Temporal connection/workflow operation failed
- `4`: malformed persisted state or bad JSON
- `6`: artifact/log/state IO failed
- `1`: unexpected failure

## Temporal Workflow

Workflow name:

```text
OSSContributionWorkflow
```

Task queue default:

```text
mamut-temporal-gateway
```

Signals:

- `ApprovalDecisionSignal`
- `CancelRequestedSignal`

Queries:

- `CurrentStatus`
- `CurrentApprovalRequest`
- `ArtifactIndex`

Current V1 workflow:

```text
repo_preflight -> issue_investigate -> plan -> plan_approval_wait -> validate -> final_report -> done
```

The workflow calls `oss-contrib-phase` for each phase with:

```text
--run-id <run-id>
--phase <phase>
--repo-policy temporal
--input-file runs/mamut-lab-temporal/<run-id>/input.json
--runs-root runs/mamut-lab-temporal
--lab-root ${LAB_ROOT}
--dry-run
```

The workflow stores phase artifact, log, and state-fragment references in
Temporal workflow state and mirrors them through gateway status/artifact
responses. `return-to-step` currently ends the workflow as `returned_to_step`;
loopback execution is intentionally left for the write-capable path.
