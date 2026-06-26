#!/usr/bin/env bash
# install.sh — link (or copy) this repo's AI tooling into the right locations.
#
#   ./install.sh [--copy] [--dry-run] [--lab-root DIR]
#
# Targets:
#   claude/global  -> ~/.claude            (skills, agents, dream.yml)
#   claude/lab      -> <lab-root>/.claude   (skills, agents, commands, rules, hooks)
#   codex           -> ~/.codex            (skills, rules)
#
# Default is symlink (live-editable). Pass --copy for a static snapshot.
# Settings ship only as *.example — this script never overwrites your real
# settings.json / config.toml. Apply those by hand (see docs/INSTALL.md).

set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MODE="symlink"
DRY=0
LAB_ROOT="${LAB_ROOT:-}"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --copy) MODE="copy"; shift ;;
    --dry-run) DRY=1; shift ;;
    --lab-root) LAB_ROOT="$2"; shift 2 ;;
    -h|--help) sed -n '2,20p' "$0"; exit 0 ;;
    *) echo "unknown arg: $1" >&2; exit 2 ;;
  esac
done

say() { printf '%s\n' "$*"; }
run() { if [[ "$DRY" -eq 1 ]]; then say "DRY  $*"; else eval "$*"; fi; }

# Link or copy SRC dir contents into DEST dir (per-entry, non-destructive-ish).
place() {
  local src="$1" dest="$2"
  [[ -d "$src" ]] || { say "skip (no src): $src"; return; }
  run "mkdir -p '$dest'"
  local entry name
  for entry in "$src"/*; do
    [[ -e "$entry" ]] || continue
    name="$(basename "$entry")"
    if [[ "$MODE" == "symlink" ]]; then
      run "ln -sfn '$entry' '$dest/$name'"
    else
      run "cp -R '$entry' '$dest/$name'"
    fi
  done
}

say "repo:  $REPO"
say "mode:  $MODE$([[ $DRY -eq 1 ]] && echo ' (dry-run)')"

# --- Global Claude ---
place "$REPO/claude/global/skills" "$HOME/.claude/skills"
place "$REPO/claude/global/agents" "$HOME/.claude/agents"
if [[ "$MODE" == "symlink" ]]; then
  run "ln -sfn '$REPO/claude/global/dream.yml' '$HOME/.claude/dream.yml'"
else
  run "cp '$REPO/claude/global/dream.yml' '$HOME/.claude/dream.yml'"
fi

# --- Global Codex ---
place "$REPO/codex/skills" "$HOME/.codex/skills"

# --- Lab Claude (needs --lab-root or $LAB_ROOT) ---
if [[ -n "$LAB_ROOT" ]]; then
  place "$REPO/claude/lab/skills"   "$LAB_ROOT/.claude/skills"
  place "$REPO/claude/lab/agents"   "$LAB_ROOT/.claude/agents"
  place "$REPO/claude/lab/commands" "$LAB_ROOT/.claude/commands"
  place "$REPO/claude/lab/rules"    "$LAB_ROOT/.claude/rules"
  place "$REPO/claude/lab/hooks"    "$LAB_ROOT/.claude/hooks"
else
  say ""
  say "note: lab .claude/ not installed — pass --lab-root /path/to/your/lab to include it."
fi

say ""
say "done. Settings are templates: copy the *.example files by hand (see docs/INSTALL.md)."
