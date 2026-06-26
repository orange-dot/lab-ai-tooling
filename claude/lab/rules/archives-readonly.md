---
paths: "archives/**"
---

# archives/ is read-only source material

- `archives/*.zip` are **original source bundles** kept deliberately. Treat
  them as reference material, not as editable files.
- Never `rm`, `mv`, or redirect into `archives/*.zip`. The
  `archives-guard.sh` hook enforces this at the Bash layer; this rule tells
  the model not to attempt it in the first place.
- Do not re-extract a ZIP on top of an existing extracted tree. If a working
  copy already lives under `workspace/<theme>/`, modify that working copy
  instead.
- Older duplicate ZIPs (e.g. `project-main(1).zip`) are retained here on
  purpose as provenance. Leave them alone.
- When a new ZIP arrives, extract it into the correct theme under
  `workspace/<theme>/`, then update `LAB_LAYOUT.md`.
