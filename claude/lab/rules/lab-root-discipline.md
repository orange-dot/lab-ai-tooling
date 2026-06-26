---
paths: "*.md"
---

# Lab root discipline

Rules for root-level Markdown (directly under `${LAB_ROOT}/`).
Grounded in `AGENTS.md` and `LAB_LAYOUT.md`.

- The root is a lab workspace, **not** an application. No root *application*
  build pipeline — do not invent one. The root tooling layer under
  `tests/`/`plugins/` has its own checks (see `AGENTS.md`).
- Primary grouping is by theme: `systems`, `platform`, `obsidian`, `research`,
  `product`. Do not reorganize by language.
- Preserve upstream project names exactly when extracting. Theme folders stay
  lowercase. The typo `mamit-sint-hw-remote-up-21-4` is intentional — do not
  "fix" it.
- Never extract duplicate ZIPs. If both `project-main.zip` and
  `project-main(1).zip` exist, the newer one is extracted; the older remains in
  `archives/` only.
- When adding, moving, or removing a project, update `LAB_LAYOUT.md` in the same
  change.
- The root uses an external Git directory (`.git` is a gitdir pointer, not a
  repo). Do not initialize or repair root Git metadata unless asked.
- If a child project ships its own `CLAUDE.md` or `AGENTS.md`, that file
  governs work inside the child. Root-level rules only govern the layout
  around it.
- New archives follow existing names: `project-main.zip`, `project-master.zip`,
  or `project-remote-up-YYYY-M.zip`.
