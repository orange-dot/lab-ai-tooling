# Install & wiring

## 1. Skills / agents / commands / hooks

Run the installer from the repo root:

```bash
./install.sh --lab-root /path/to/your/lab          # symlink (default)
./install.sh --copy --lab-root /path/to/your/lab   # static copy
./install.sh --dry-run --lab-root /path/to/your/lab
```

It places:

| Source                  | Target                       |
|-------------------------|------------------------------|
| `claude/global/skills`  | `~/.claude/skills`           |
| `claude/global/agents`  | `~/.claude/agents`           |
| `claude/global/dream.yml` | `~/.claude/dream.yml`      |
| `codex/skills`          | `~/.codex/skills`            |
| `claude/lab/*`          | `<lab-root>/.claude/*`       |

Symlink mode keeps everything live-editable from the repo. Omit `--lab-root` to
install only the global Claude + Codex tooling.

## 2. Settings (manual)

Settings are templates so the installer can't clobber your real config. Apply
them by hand:

```bash
# Claude — global
cp claude/global/settings.json.example       ~/.claude/settings.json
cp claude/global/settings.local.json.example ~/.claude/settings.local.json

# Claude — lab
cp claude/lab/settings.json.example          <lab-root>/.claude/settings.json
cp claude/lab/settings.local.json.example    <lab-root>/.claude/settings.local.json

# Codex
cp codex/config.toml.example                 ~/.codex/config.toml
cp codex/rules/default.rules.example         ~/.codex/rules/default.rules
```

Then edit each to taste:

- **`config.toml`** — add a `[projects."…"]` trust block per repo you trust, and
  point `[marketplaces.mamut-lab-local].source` at wherever you put
  `lab-root-tooling/`.
- **`settings.json`** (global Claude) — the allowlist is a generic starting set;
  add your own `Bash(...)` / `WebFetch(domain:...)` entries.
- The `*.local.json` files are meant to be machine-local and gitignored on your
  own machine.

## 3. Lab Python tooling

```bash
cd lab-root-tooling
python3 -m unittest discover -s tests
```

> Note: the tooling discovers the lab by walking up for a lab-root marker, so the
> tests expect to run inside an actual lab checkout (or with `LAB_ROOT` set).
> Outside a lab they raise `Could not find lab root` — that's expected, not a
> defect.

The plugins under `lab-root-tooling/plugins/` are wired into Codex via the
`[marketplaces.mamut-lab-local]` + `[plugins."…@mamut-lab-local"]` blocks in
`config.toml`. `LAB_TOOLING_IMPLEMENTATION.md` is the command index;
`AGENTS.md` documents the layer's conventions.

Copy `lab-root-tooling/LAB_LAYOUT.md.example` to `<lab-root>/LAB_LAYOUT.md` and
regenerate it for your own projects with `/lab-inventory`.
