# /lab-inventory

Print a one-screen inventory of every project in the lab, grouped by theme.

## Usage

```
/lab-inventory
```

No arguments.

## Behavior

Invokes the `lab-inventory` skill. Produces:

1. A table of `workspace/` projects, rows ordered by theme → project name.
2. Columns: Project · Theme · Own CLAUDE · Own AGENTS · Smoke.
3. A drift block at the end: anything in `LAB_LAYOUT.md` not on disk, or
   on disk not in `LAB_LAYOUT.md`.

## Notes

- Reads `LAB_LAYOUT.md` as the human-readable index, but reconciles
  against the actual `workspace/` tree (the index can lag).
- Does not mutate anything.
- For deeper views, follow up with `/lab-pick <name>` or
  `/lab-smoke <name>`.

## See also

- `lab-inventory` skill (the actual logic).
- `/lab-pick` to navigate into a specific project.
- `/lab-smoke` to run a project's canonical smoke path.
