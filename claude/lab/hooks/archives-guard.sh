#!/usr/bin/env bash
# archives-guard.sh — PreToolUse(Bash) hook.
#
# Refuses Bash invocations that would mutate or destroy archives/*.zip,
# or that would unzip into an existing workspace/ project without
# explicit consent. Exits non-zero to block the call.
#
# The Bash tool passes the command via stdin as JSON; the actual command
# string is at .tool_input.command. We grep with a permissive regex to
# avoid pulling in jq.

set -u

# Read the tool input payload from stdin.
payload="$(cat)"

# Extract the command string. Tolerant of formatting: strip newlines,
# then capture between "command":"..." with naive escape handling.
cmd="$(printf '%s' "$payload" \
    | tr '\n' ' ' \
    | sed -nE 's/.*"command"[[:space:]]*:[[:space:]]*"((\\.|[^"\\])*)".*/\1/p')"

# If we couldn't extract a command, do not block.
if [[ -z "$cmd" ]]; then
    exit 0
fi

block() {
    # stderr message is shown back to Claude as the block reason.
    echo "archives-guard: refused — $1" >&2
    exit 2
}

# 1. rm / mv / cp -f / shred targeting archives/*.zip.
if [[ "$cmd" =~ (rm|mv|cp[[:space:]]+-[a-zA-Z]*f|shred)[[:space:]].*archives/ ]]; then
    block "destructive op on archives/ — archives/*.zip is read-only reference material"
fi

# 2. Output redirection into archives/.
if [[ "$cmd" =~ \>[[:space:]]*archives/ ]] || [[ "$cmd" =~ \>\>[[:space:]]*archives/ ]]; then
    block "redirect into archives/ — archives are read-only"
fi

# 3. unzip targeting workspace/<theme>/<existing>.
#    Catch the common shapes: `unzip ... -d <dir>` or `unzip ... <file> -d <dir>`.
if [[ "$cmd" =~ unzip[[:space:]] ]]; then
    target="$(printf '%s' "$cmd" | sed -nE 's/.*-d[[:space:]]+([^[:space:]]+).*/\1/p')"
    if [[ -n "$target" ]] && [[ -d "$target" ]] \
       && [[ "$target" =~ /workspace/ ]] \
       && [[ -n "$(ls -A "$target" 2>/dev/null)" ]]; then
        block "unzip into existing non-empty $target — would clobber a tracked project"
    fi
fi

# 4. git init at the lab root (AGENTS.md says no shared root history).
if [[ "$cmd" =~ ^[[:space:]]*git[[:space:]]+init([[:space:]]|$) ]]; then
    # Only block if we're at the lab root.
    if [[ -f "${LAB_ROOT:-$PWD}/LAB_LAYOUT.md" ]] && [[ "${LAB_ROOT:-$PWD}" == "$PWD" ]]; then
        block "git init at lab root — AGENTS.md forbids shared root history; init in a child project instead"
    fi
fi

exit 0
