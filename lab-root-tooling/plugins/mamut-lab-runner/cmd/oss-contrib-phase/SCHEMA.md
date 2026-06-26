# oss-contrib-phase contract

`oss-contrib-phase` is the host-side execution boundary for the OSS contribution n8n flow.
n8n owns orchestration, approvals, waits, retries, and summaries. This binary owns
policy validation, prompt assembly, Codex/Gemini/gh/git execution, artifacts, logs,
and phase state.

## Invocation

Required after merging flags and `--input-file` JSON:

- `--run-id <RUN_ID>`: `^[A-Za-z0-9-]{16,80}$`
- `--phase <PHASE>`: one of the supported OSS phases
- `--repo-policy <POLICY>`: policy file id under `oss-policies/`

Optional:

- `--input-file <PATH>`: JSON input under `--runs-root`
- `--approval-token <TOKEN>`: required for write phases
- `--runs-root <PATH>`: default `${LAB_ROOT}/runs/oss-contrib`
- `--lab-root <PATH>`: default `${LAB_ROOT}`
- `--max-candidates <N>`: search result limit, `1..20`
- `--max-wallclock-secs <N>`: default `900`
- `--dry-run`: write artifacts without invoking Codex, Gemini, git, or gh
- `--version`: print binary version and detected tool paths

Legacy `claude_review` is accepted for existing n8n executions, but it invokes
Gemini and writes legacy-named artifacts.

For pre-argv-mode n8n Execute Command nodes, operator text must be written to
`--input-file`. Command strings may contain only controlled workflow values.

## Input JSON

```json
{
  "repo_policy": "dotnet-runtime",
  "search_query": "repo:dotnet/runtime is:issue is:open label:help-wanted",
  "max_candidates": 5,
  "target": "workspace/platform/runtime",
  "issue_url": "https://github.com/dotnet/runtime/issues/123291",
  "pr_url": "https://github.com/dotnet/runtime/pull/127344",
  "branch_name": "issue-123291-optimizebools-upstream",
  "dry_run": true,
  "notes": "operator context"
}
```

## Approval token

Write phases require a deterministic local approval token:

```text
approve:<phase>:<run-id>
```

This token is not a secret. It is a guardrail proving the n8n graph passed through
the intended human approval node before invoking the write phase.

Write phases:

- `branch_prepare`
- `implement`
- `push_branch`
- `create_draft_pr`
- `post_comment`
- `rerun_ci`
- `nudge_followup`

## Output JSON

Every invocation prints one JSON object to stdout:

```json
{
  "schema_version": 1,
  "ok": true,
  "replay": false,
  "run_id": "20260427T120000Z-oss-flow",
  "phase": "issue_investigate",
  "repo_policy": "dotnet-runtime",
  "started_at": "2026-04-27T12:00:00Z",
  "ended_at": "2026-04-27T12:01:00Z",
  "duration_ms": 60000,
  "executable": "codex",
  "argv_redacted": ["codex", "exec", "--sandbox", "read-only", "-C", "<target>", "<prompt:issue_investigate.md>"],
  "exit_code": 0,
  "artifact": {
    "path": "${LAB_ROOT}/runs/oss-contrib/<run-id>/artifacts/issue_investigate.md",
    "sha256": "..."
  },
  "log": {
    "path": "${LAB_ROOT}/runs/oss-contrib/<run-id>/logs/issue_investigate.log"
  },
  "state_fragment": {
    "path": "${LAB_ROOT}/runs/oss-contrib/<run-id>/state/issue_investigate.json"
  },
  "next_phase_hint": "plan",
  "error": null
}
```

Failures use `ok: false` and include `error.code`, `error.message`, and optional
`error.details`.

## Exit codes

- `0`: phase succeeded
- `2`: validation failed
- `3`: preflight failed
- `4`: phase produced no parseable output
- `5`: wallclock budget exceeded
- `6`: artifact/log/state IO failed
- `1`: unexpected failure
