# Mamut Lab Runner

This plugin is the host-local runtime for the Mamut n8n portfolio exhibits.
Each exhibit uses n8n differently and keeps validation in a local binary instead
of embedding trust decisions in workflow JSON.

## Exhibit Catalog

| Exhibit | Workflow | Host boundary | Demonstrates | Recording |
| --- | --- | --- | --- | --- |
| #1 Runner-based | `n8n/mamut_codex_pipeline.workflow.json` | Python runner + Cooperations YAML | HTTP/API integration, idempotent runner state, external FSM | `recordings/mamut-codex-runner.mp4` |
| #2 Direct Go | `n8n/mamut_codex_direct.workflow.json` | `mamut-codex-phase` | n8n as FSM, Go static binary, shell lint discipline | `recordings/mamut-codex-direct.mp4` |
| #3 OSS contrib | `n8n/oss_contrib_pipeline.workflow.json` | `oss-contrib-phase` | OSS candidate intake and review workflow | `recordings/oss-contrib-pipeline.mp4` |
| #4 Cooperations runtime | `n8n/mamut_cooperations.workflow.json` | `mamut-coop-step` + `coop step` | Cross-process step/resume, Cooperations as FSM, upstreamable Go API | `recordings/mamut-cooperations-runtime.mp4` |
| #5 Temporal-backed | `n8n/temporal_oss_contrib.workflow.json` | `mamut-temporal-gateway` + Temporal worker | n8n approvals over durable Temporal execution | `recordings/temporal-oss-contrib.mp4` |

The recordings are portfolio targets; the workflows and binaries are the
load-bearing implementation.

## Exhibit #5 Shape

`temporal_oss_contrib.workflow.json` uses n8n as the operator shell and
`mamut-temporal-gateway` as the typed HTTP boundary. Temporal owns the durable
run state while the worker invokes `oss-contrib-phase` in read-only dry-run mode
for `repo_preflight`, `issue_investigate`, `plan`, `validate`, and
`final_report`.

```mermaid
flowchart LR
  Form[Start form] --> Start[POST /runs]
  Start --> Status[GET /runs/run_id]
  Status --> Gate{waiting approval?}
  Gate -- yes --> Wait[n8n approval form]
  Wait --> Signal[POST approval signal]
  Signal --> Final[GET final status]
  Gate -- running --> Poll[Poll delay]
  Poll --> Status
  Final --> Summary[Artifact summary]
```

## Exhibit #4 Shape

`mamut_cooperations.workflow.json` reuses
`flows/mamut_codex_pipeline.yaml`. n8n owns Form/Wait UX and calls
`mamut-coop-step`; Cooperations owns the flow engine, `.cooperations` store,
snapshot, handoff history, TUI/status compatibility, and agent execution.

```mermaid
flowchart LR
  Form[Start form] --> Fields[Edit Coop Inputs]
  Fields --> Init[mamut-coop-step init]
  Init --> Input
  Input --> Step[mamut-coop-step start]
  Step --> Coop[coop step start]
  Coop --> Gate{waiting approval?}
  Gate -- yes --> Wait[n8n Wait/Form]
  Wait --> ResumeInput[Write approval JSON]
  ResumeInput --> Resume[mamut-coop-step resume]
  Resume --> CoopResume[coop step resume]
  CoopResume --> Gate
  Gate -- no --> Summary[Run summary]
```

## Assumptions

- v1 is host-local n8n. `codex`, `gemini`, `mamut-coop-step`, and `coop` are
  installed on the host PATH or passed by absolute path.
- No Containerfile is shipped for Exhibit #4 in v1; the container path is future
  work.
- `danger-full-access` is hard-rejected in v1. The allowed sandbox values are
  `read-only` and `workspace-write`.
- Approval `edit` is a UI label that emits `return-to-step` semantics through
  Cooperations. It is not a new engine state in v1.
- The active Cooperations workspace is a real clone at
  `workspace/platform/cooperations`, not a `git init` copy.
- `mamut-coop-step` starts with a CLI boundary to `coop step`. A Go-module import
  can be evaluated later if the public API stabilizes enough to justify the
  tighter coupling.

## Runtime Layout

For run id `<run-id>`:

```text
runs/mamut-lab-n8n/<run-id>/
  artifacts/
  logs/
  state/
  cooperations/
  generated/
```

The wrapper sets:

```text
COOPERATIONS_DIR=runs/mamut-lab-n8n/<run-id>/cooperations
COOPERATIONS_GENERATED_DIR=runs/mamut-lab-n8n/<run-id>/generated
```

## Build

```bash
make build
make coop
```

`make build` produces:

- `bin/mamut-codex-phase`
- `bin/oss-contrib-phase`
- `bin/mamut-coop-step`
- `bin/mamut-temporal-gateway`
- `bin/lint-mamut-workflow`

`make coop` builds `workspace/platform/cooperations/coop`.

## Verification

```bash
go test ./...
go run ./cmd/lint-mamut-workflow ./n8n/mamut_cooperations.workflow.json
go run ./cmd/lint-mamut-workflow ./n8n/mamut_codex_direct.workflow.json
go run ./cmd/lint-mamut-workflow ./n8n/oss_contrib_pipeline.workflow.json
go run ./cmd/lint-mamut-workflow ./n8n/temporal_oss_contrib.workflow.json
```

## Temporal Dev Smoke

The Exhibit #5 smoke uses a local Temporal CLI dev server, a worker, and a
gateway. It proves approval completion, gateway restart recovery, and graceful
cancel at approval wait:

```bash
make smoke-temporal-gateway
```

Set `TEMPORAL_BIN=/path/to/temporal` if the CLI is not available at
`/tmp/temporal-cli/temporal`. The script prints run ids, workflow ids, final
gateway statuses, Temporal statuses, artifact counts, and the log directory.

The `mamut-coop-step` test suite includes a shell-injection corpus check:
literal `;`, `$()`, backticks, and `${IFS}` in operator text fields must remain
in the input JSON and must not change host state.

## Schema

`cmd/mamut-coop-step/SCHEMA.md` mirrors the `mamut-codex-phase` output contract
and adds two n8n-facing fields:

- `step_kind`
- `approval_request`

`cmd/mamut-temporal-gateway/SCHEMA.md` pins the experimental Exhibit #5 gateway
contract. The current binary implements validation, HTTP/CLI status surfaces,
approval persistence, the `runs/mamut-lab-temporal/<run-id>` store, optional
Temporal workflow start/query/signal/cancel calls, and a `worker` mode that
wraps `oss-contrib-phase` read-only dry-run phases behind a Temporal approval
wait. Without `--connect-temporal`, it stays in local run-store mode and reports
`temporal.connected: false`.
