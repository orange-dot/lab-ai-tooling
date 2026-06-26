# Obsidian Plugin Targets

## Active code plugins

No Obsidian plugin repos are currently extracted. `workspace/obsidian/` is
reserved but empty.

## Pattern library

Archive bundles exist for Learning Coach, Research Operator, Vault Translator,
and the PKM starter kit. Rehydrate the needed bundle into `workspace/obsidian/`
and update `LAB_LAYOUT.md` before making plugin changes.

## Shared implementation shape

- `manifest.json` is a contract surface.
- `package.json` + `esbuild.config.mjs` define the build lane.
- `src/` is the real source; `main.js` is build output or entry artifact.
- The local `codex` executable path and overrides are part of runtime configuration, not a hidden implementation detail.
