# Sanitization

What was removed before publishing, and how to re-check before you re-publish a
fork.

## Excluded entirely (never in the repo)

- **Credentials** — `~/.claude/.credentials.json`, `~/.codex/auth.json`,
  `installation_id`, any `*.key` / `*.pem`.
- **Runtime state / history** — every `history.jsonl`, `*.sqlite*`,
  `stats-cache.json`, `models_cache.json`, `plugin-catalog-cache.json`,
  `scheduled_tasks.lock`, and all session/cache/shell-snapshot/file-history dirs.
- **Codex `memories/` tree** — personal notes and project context, including a
  GPG-key reference. Dropped in full.
- **`_retired/`** skills/agents/commands and `__pycache__/`.
- **Vendored copyrighted book corpora & build artifacts** — commercial Go book
  PDFs (`go-library/sources/`), full extracted book text (`go-library`,
  `modern-c-library` *Modern C* CC BY-NC-ND, `compiler-design-in-c` Holub), and
  compiled binaries (`mamut-lab-runner/bin/`). The plugin code/scripts/manifests
  stay; each gutted `references/` keeps a README explaining how to regenerate the
  corpus from your own copy of the source. Only `cpp-core-guidelines` (CC-BY) and
  the user-authored `rust-language-library` maps ship with reference text.
- **Third-party marketplace skills/plugins** — akka, aspire, csharp, dotnet
  (devcert, project-structure, local-tools, slopwatch, crap-analysis, ponytail*),
  efcore, supabase, testcontainers, playwright, vercel, figma, frontend-design,
  skill-creator, opentelemetry, mjml, ilspy, screenshot, microsoft-extensions,
  snapshot-testing, serialization, database-performance, package-management.
  These are other people's work; only my own authored skills are included.

## Sanitized into `*.example` templates

The raw `settings.json` / `settings.local.json` / `config.toml` /
`default.rules` are **not** shipped. The committed `*.example` files are curated
templates that:

- Replace machine paths (`/home/<user>/...`, `/root/...`) with `${HOME}` / `${LAB_ROOT}` placeholders.
- Drop personal `[projects."…"]` trust entries, leaving one placeholder.
- Strip personal git commit-message templates and personal `WebFetch` domains,
  keeping only generic public ones (`arxiv.org`, `github.com`, `docs.rs`,
  `example.com`).
- Remove all OAuth/token-exchange command rules from the Codex allowlist; only a
  handful of safe, generic `prefix_rule` examples remain.

The hook scripts (`session-init.sh`, `archives-guard.sh`) were already path-
portable (`${LAB_ROOT:-$PWD}`) and ship unchanged.

## Re-check before re-publishing

`.gitignore` blocks the sensitive classes above. Before pushing a fork, run a
secret scan over the tree and confirm only intended placeholders match:

```bash
git grep -nIE '/home/[a-z]+|/root/|api[_-]?key|secret|token|BEGIN .*PRIVATE KEY' || echo clean
# and confirm no state slipped in:
find . \( -name '*.sqlite*' -o -name auth.json -o -name '.credentials.json' \
        -o -name history.jsonl -o -name __pycache__ -o -name memories \) -print
```

Optionally run `gitleaks detect` for good measure.
