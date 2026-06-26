#!/usr/bin/env bash
# session-init.sh — SessionStart hook for the lab workspace.
#
# Pure echo. Prints a one-screen orientation: lab root, workspace
# project counts by theme, and any drift between LAB_LAYOUT.md and the
# actual directory state. No mutation, no slow scans.

set -u

LAB_ROOT="${LAB_ROOT:-$PWD}"
# Defensive: if the harness left the literal ${cwd} unsubstituted, fall back.
if [[ "$LAB_ROOT" == '${cwd}' ]] || [[ -z "$LAB_ROOT" ]]; then
    LAB_ROOT="$PWD"
fi

# If we're not at the lab root (a child Claude Code session in a
# subdir), say so and stop. We don't pollute child-project sessions.
if [[ ! -f "$LAB_ROOT/LAB_LAYOUT.md" ]]; then
    exit 0
fi

echo "── lab workspace ──"
echo "root: $LAB_ROOT"

# Count extracted projects per theme. -maxdepth 1 keeps it bounded.
themes=("systems" "platform" "obsidian" "research" "product")
echo
echo "workspace/   theme"
for t in "${themes[@]}"; do
    w=$(find "$LAB_ROOT/workspace/$t" -mindepth 1 -maxdepth 1 -type d 2>/dev/null | wc -l)
    printf "%6d       %s\n" "$w" "$t"
done

# Drift hint: workspace project basenames present on disk that
# LAB_LAYOUT.md does not name.
present="$(find "$LAB_ROOT/workspace" -mindepth 2 -maxdepth 2 -type d 2>/dev/null \
    | sed 's|.*/||' | sort -u)"
present_count=$(printf '%s\n' "$present" | grep -c .)
missing=0
while IFS= read -r name; do
    [[ -z "$name" ]] && continue
    grep -qF -- "$name" "$LAB_ROOT/LAB_LAYOUT.md" 2>/dev/null || missing=$((missing + 1))
done <<< "$present"

echo
if [[ "$missing" -ne 0 ]]; then
    echo "drift hint: $present_count workspace projects on disk; $missing not named in LAB_LAYOUT.md."
    echo "            (heuristic; check git diff -- LAB_LAYOUT.md if surprised)"
else
    echo "LAB_LAYOUT.md names all $present_count workspace projects."
fi

echo "── end ──"
exit 0
