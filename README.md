# lab-ai-tooling

A portable bundle of my AI coding tooling — skills, subagents, slash commands,
hooks, rules, and a small Python lab-tooling layer — for **Claude Code** and the
**Codex CLI**. Tooling only: no project source, no secrets, no chat history.

It gathers three things that normally live scattered across a machine:

1. **Lab-local Claude config** — skills/agents/commands/rules/hooks that ride
   inside a multi-project "lab" workspace.
2. **Global Claude config** — my hand-authored `~/.claude` skills + agents and
   the `dream.yml` memory-consolidation profile.
3. **Global Codex config** — my hand-authored `~/.codex` skills, plus sanitized
   `config.toml` and command-allowlist examples.

Third-party marketplace skills/plugins (akka, aspire, supabase, vercel,
playwright, the dotnet-skills pack, etc.) are intentionally **excluded** — they
aren't mine to redistribute.

## Layout

```
claude/
  global/   skills/ agents/ dream.yml  settings*.example   -> ~/.claude
  lab/      skills/ agents/ commands/ rules/ hooks/ settings*.example  -> <lab>/.claude
codex/      skills/ rules/ config.toml.example             -> ~/.codex
lab-root-tooling/
  plugins/ lab_tools/ tests/ AGENTS.md  LAB_TOOLING_*.md    Python tooling layer
docs/       INSTALL.md  SANITIZATION.md
install.sh  .gitignore  LICENSE
```

Counts: 13 global + 24 lab Claude skills, 23 authored Codex skills, 21 agents
(13 global + 8 lab), 7 commands, 2 rules, 2 hooks, 17 lab plugins.

## Install

```bash
# symlink everything into ~/.claude, ~/.codex, and a lab .claude (live-editable)
./install.sh --lab-root /path/to/your/lab

# or a static copy instead of symlinks
./install.sh --copy --lab-root /path/to/your/lab

# preview without writing anything
./install.sh --dry-run --lab-root /path/to/your/lab
```

Settings/config ship **only as `*.example`** — the installer never touches your
real `settings.json` / `config.toml`. Merge those by hand; see
[docs/INSTALL.md](docs/INSTALL.md).

## Sanitization

Everything machine-specific or personal was stripped before publishing — see
[docs/SANITIZATION.md](docs/SANITIZATION.md). If you fork and re-publish, re-run
the secret scan documented there first.

## License

[MIT](LICENSE).
