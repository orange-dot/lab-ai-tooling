# /new-snapshot

Extract a new ZIP from `archives/` into the correct theme folder and update
`LAB_LAYOUT.md`. Never overwrites an existing extracted tree.

## Usage

```
/new-snapshot <zip-name>
```

`<zip-name>` is the file in `archives/` (with or without the `.zip`
suffix). Example: `/new-snapshot new-thing-main.zip`.

## Behavior

1. Resolve `archives/<zip-name>` — confirm the file exists and is a ZIP.
2. Target is always `workspace/<theme>/` (the lab is workspace-only;
   `forks/` is retired). The ZIP's stem keeps its upstream name.
3. Ask the user for the theme (`systems`, `platform`, `obsidian`,
   `research`, `product`) if it cannot be inferred from content.
4. Refuse if the target directory already contains a tree with the same
   stem. Do not overwrite; tell the user to pick a different approach.
5. Run `unzip -q archives/<zip-name> -d <target-theme>/`.
6. Remind the user to update `LAB_LAYOUT.md`. Optionally propose the
   diff.

## Safety

- Never deletes archives. The `archives-guard.sh` hook enforces this at
  the Bash layer.
- Never extracts a duplicate `(1).zip` if a sibling without `(1)` was
  already extracted.
- Does not create a git repo in the lab root (root has no shared git
  history).

## See also

- `LAB_LAYOUT.md` — maintain after every structural change.
- `AGENTS.md` — authoritative rules for extraction.
