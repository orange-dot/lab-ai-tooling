---
name: linux-audio-docs-linter
description: Enforce the numbered reading-order index and ADR workflow used in `mamut-platform` (and any other project that adopts the same docs convention). Use when editing or adding a numbered doc, or when the index drifts from what's on disk.
allowed-tools: Read, Grep, Glob
---

# linux-audio-docs-linter

## What it does

`mamut-platform` and several other lab projects organize their docs
with a numbered reading-order index — `00-overview.md`, `01-foo.md`,
`02-bar.md`, etc. — and an ADR workflow under `docs/adrs/`. This
skill checks that the index is internally consistent and that the
ADR workflow is followed.

## Checks

1. **Numbered prefix uniqueness.** Each `NN-*.md` has a unique `NN`
   in its directory; no `02-foo.md` and `02-bar.md` side by side.
2. **No gaps without rationale.** If `01`, `02`, `04` exist but `03`
   does not, README/index notes the deletion (e.g. "03 retired —
   superseded by ADR-0007"); otherwise flag.
3. **Index sync.** The README or `00-overview.md` lists every
   numbered doc that exists on disk and only those. New docs added
   without an index entry → `blocker`. Stale entries pointing to
   deleted files → `blocker`.
4. **Heading-level discipline.** Each numbered doc has exactly one
   `# H1` matching its title; subsequent levels are `##`/`###`
   without skipping.
5. **Cross-references.** Internal links between numbered docs use
   relative paths (`./05-host-boundary.md`), not absolute lab paths.
6. **ADR workflow.**
   - `docs/adrs/` exists with an `index.md` (or `README.md`).
   - Each ADR file is `NNNN-title-slug.md` (4-digit, kebab title).
   - Each ADR has a `Status:` line with one of `Proposed`,
     `Accepted`, `Superseded`, `Deprecated`, `Rejected`.
   - Superseded ADRs link forward to the superseder; the superseder
     links back.
7. **Bilingual pair**, if the project ships SR/SR-CYRL: the numbered
   index in each language has the same `NN` set (call out to
   `bilingual-pair-diff` for content parity).

## Procedure

1. Locate the docs root (commonly `docs/`).
2. Glob `[0-9][0-9]-*.md` and ADR files; check the seven rules.
3. Report mismatches with file:line.

## Output

Severities: `blocker`, `concern`, `nit`.

## Related

- `adr-workflow` — companion skill specifically about ADR authoring.
- `bilingual-pair-diff` — for the bilingual sub-check.
