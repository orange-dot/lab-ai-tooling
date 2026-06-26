# mamut-codex-phase contract

`mamut-codex-phase` is the host-side privilege boundary for the Mamut direct n8n flow.
n8n owns orchestration. This binary owns validation, prompt assembly, Codex/Gemini CLI
execution, artifacts, logs, and phase state.

## Invocation

Required after merging flags and `--input-file` JSON:

- `--run-id <RUN_ID>`: `^[A-Za-z0-9-]{16,80}$`
- `--phase <PHASE>`: one of `architect`, `gemini_review`, `plan_refine`, `implement`, `gemini_final`, `final_report`
- `--target <SELECTOR>`: path under `workspace/`
- `--sandbox <MODE>`: `read-only` or `workspace-write`; this may be supplied by input JSON
- `--profile <PROFILE>`: currently `mamut_codex`

Optional:

- `--capabilities <CSV>`: `plugin:<name>` or `plugin_skill:<plugin>:<skill>`
- `--max-turns <N>`: `1..5`
- `--max-tokens <N>`
- `--max-wallclock-secs <N>`: default `600`
- `--input-file <PATH>`: JSON file under `--runs-root`
- `--runs-root <PATH>`: default `/mamut-lab/runs/mamut-lab-n8n`
- `--lab-root <PATH>`: default `/mamut-lab`
- `--dry-run`: write artifacts without invoking Codex or Gemini
- `--version`: print binary version and detected CLI paths

Legacy `claude_review` and `claude_final` phase names are accepted for existing
n8n executions, but they invoke Gemini and write legacy-named artifacts.

For pre-argv-mode n8n v1, operator text must be written to `--input-file`.
The shell command may contain only controlled values:

```text
mamut-codex-phase --run-id <ID> --phase <PHASE> --input-file <PATH>
```

## Input JSON

The input file may provide:

```json
{
  "target": "workspace/product/n8n",
  "sandbox": "read-only",
  "implementSandbox": "read-only",
  "profile": "mamut_codex",
  "capabilities": [
    "plugin:modern-c-library",
    "plugin_skill:cpp-core-guidelines:theme-safety-reviewer"
  ],
  "idea": "operator text",
  "prompt": "optional phase-specific prompt",
  "dry_run": true
}
```

`implementSandbox` overrides `sandbox` only for the `implement` phase. This lets the
workflow run planning and review phases read-only while keeping a separate human-approved
write-capable transition for implementation.

Flags override missing fields only; they do not need to carry operator text.

## Output JSON

Every invocation prints one JSON object to stdout:

```json
{
  "schema_version": 1,
  "ok": true,
  "replay": false,
  "run_id": "20260427T120000Z-mamut-codex-direct",
  "phase": "architect",
  "started_at": "2026-04-27T12:00:00Z",
  "ended_at": "2026-04-27T12:00:42Z",
  "duration_ms": 42000,
  "executable": "codex",
  "argv_redacted": ["exec", "-m", "gpt-5.4", "--sandbox", "read-only", "-C", "<target>", "<prompt:architect.md>"],
  "exit_code": 0,
  "model": "gpt-5.4",
  "tokens_in": 0,
  "tokens_out": 0,
  "cost_usd_estimate": 0,
  "artifact": {
    "path": "/mamut-lab/runs/mamut-lab-n8n/<run-id>/artifacts/architect.md",
    "sha256": "..."
  },
  "log": {
    "path": "/mamut-lab/runs/mamut-lab-n8n/<run-id>/logs/architect.log"
  },
  "state_fragment": {
    "path": "/mamut-lab/runs/mamut-lab-n8n/<run-id>/state/architect.json"
  },
  "next_phase_hint": "gemini_review",
  "error": null
}
```

Failures use `ok: false` and include `error.code`, `error.message`, and optional `error.details`.

## Exit codes

- `0`: phase succeeded
- `2`: validation failed
- `3`: preflight failed
- `4`: phase produced no parseable output
- `5`: wallclock budget exceeded
- `6`: artifact/log/state IO failed
- `1`: unexpected failure
