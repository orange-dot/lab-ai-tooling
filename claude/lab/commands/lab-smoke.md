# /lab-smoke

Run the canonical smoke path of a named lab project.

## Usage

```
/lab-smoke <project>
```

`<project>` is a bare stem (e.g. `ekk-runtime`, `mamut-sint-sw`,
`mamut-diverter`, `pc4-microkit-studio`).

## Behavior

1. Resolve the project using `lab-inventory` conventions (workspace-only).
   Ask if the stem is ambiguous.
2. Look up the project in the `project-smoke-runner` skill's per-project
   smoke registry.
3. If missing from the registry, read the project's README and report the
   declared smoke path without executing an unfamiliar command.
4. Run the declared smoke command. Report exit code, duration, and the
   last ~20 lines of output.

## Safety

- Umbrella snapshots (`mamut-os*`) have no root smoke — report this and
  suggest a specific subtree.
- Docs-only projects (e.g. `mamut-platform-remote-up-21-4`) have no source
  smoke — report "docs-only".
- Rig-dependent smoke paths (hardware-in-the-loop) are skipped unless the
  user confirms the rig is present.

## See also

- `project-smoke-runner` skill (the smoke registry lives there).
- `/lab-pick` to switch context first.
