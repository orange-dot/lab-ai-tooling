# /lab-pick

Resolve a bare project name against the workspace snapshots, disambiguate if
more than one matches, and load the chosen project's `CLAUDE.md` and
`AGENTS.md` (if present) into context.

## Usage

```
/lab-pick <project>
```

`<project>` can be a bare stem (e.g. `superplane`, `mamut-os`,
`mamut-sint-sw`) or a qualified path.

## Behavior

1. Search for matches under `workspace/*/`:
   - exact: `workspace/<theme>/<project>`
   - suffixed working copy: `workspace/<theme>/<project>-remote-up-21-4`
2. If exactly one match: switch working context there, then `Read` the
   project's `CLAUDE.md` and `AGENTS.md`.
3. If multiple matches: present each with a one-line hint and ask the user
   to pick.
4. If zero matches: fall back to `mamut-program-map` skill in case the
   name is program vocabulary (EPM1, EPM2, etc.), then report "unknown
   project" if still nothing.
5. Print a two-line "you are now operating in: …" summary, then stop.

## Notes

- Preserve the `mamit-sint-hw` typo — do not match against
  `mamut-sint-hw`.
- Some projects moved theme on transfer (e.g. `mamut-music-os` now lives
  under `systems/`, not `product/`) — match on stem across all themes.
- Does not mutate anything. Pure navigation.

## See also

- `lab-inventory` skill for the full project matrix.
- `/lab-smoke` to run a project's canonical smoke path.
