---
name: cpp-core-guidelines-review
description: Review C++ code against the local C++ Core Guidelines snapshot. Covers rule-code lookup (e.g. I.1, R.20, CP.2, Per.3), per-section review (F, C, R, ES, CP, E, Con, T, CPL, SF, SL, Enum, In, P, I, A, NR, RF, Pro, GSL, NL, FAQ, appendices, glossary), cross-cutting theme review (safety, interfaces-and-apis, functions-and-contracts, classes-and-object-design, ownership-and-resource-lifetime, expressions-statements-and-correctness, performance, concurrency, error-handling, constants-and-immutability, templates-and-generic-programming, c-style-legacy-constraints, source-layout-and-organization, standard-library-usage, modernization-and-profiles), and broad navigation. Use when reviewing C++ code, commenting on a diff, answering "does this follow the Core Guidelines?", or grounding a code-critique in cited Core Guidelines rules.
allowed-tools: Read, Grep, Glob
---

# cpp-core-guidelines-review

## What it does

Reviews C++ code against the **local** C++ Core Guidelines snapshot that lives
under `references/` next to this `SKILL.md`. Replaces the earlier per-section
and per-theme reviewer skills — one entry point, source-strict, cites by rule
code and section.

The reference library is a Markdown extraction of the isocpp.github.io
Core Guidelines HTML, pinned by SHA256 in `references/index.md`. Do **not**
answer from general C++ knowledge or from the live isocpp.github.io site —
answer only from this local snapshot, and cite by file path + rule code.

## Local reference layout

Everything the skill reads is under `references/` beside this file:

- `references/index.md` — top-level index of sections and themes.
- `references/rules-index.md` — rule-code map (`P.1`, `I.11`, `R.20`, `CP.2`,
  `Per.3`, …) to the section that owns each rule.
- `references/metadata/library.json` — machine-readable section and theme
  metadata, including rule counts and theme linkage.
- `references/full-guidelines.md` — concatenated full extract (use sparingly,
  prefer section files).
- `references/sections/<slug>.md` — authoritative per-section extracts.
  Section slugs:
  - Front matter and overview: `front-matter`, `abstract`
  - Core: `in-introduction`, `p-philosophy`, `i-interfaces`, `f-functions`,
    `c-classes-and-class-hierarchies`, `enum-enumerations`,
    `r-resource-management`, `es-expressions-and-statements`,
    `per-performance`, `cp-concurrency-and-parallelism`, `e-error-handling`,
    `con-constants-and-immutability`, `t-templates-and-generic-programming`,
    `cpl-c-style-programming`, `sf-source-files`, `sl-the-standard-library`
  - Support: `a-architectural-ideas`, `nr-non-rules-and-myths`,
    `rf-references`, `pro-profiles`, `gsl-guidelines-support-library`,
    `nl-naming-and-layout-suggestions`,
    `faq-answers-to-frequently-asked-questions`
  - Appendices and back matter: `appendix-a-libraries`,
    `appendix-b-modernizing-code`, `appendix-c-discussion`,
    `appendix-d-supporting-tools`, `glossary`,
    `todo-unclassified-proto-rules`, `bibliography`
- `references/themes/<slug>.md` — cross-cutting theme extracts. Theme slugs:
  `safety`, `interfaces-and-apis`, `functions-and-contracts`,
  `classes-and-object-design`, `ownership-and-resource-lifetime`,
  `expressions-statements-and-correctness`, `performance`, `concurrency`,
  `error-handling`, `constants-and-immutability`,
  `templates-and-generic-programming`, `c-style-legacy-constraints`,
  `source-layout-and-organization`, `standard-library-usage`,
  `modernization-and-profiles`.

## Routing — pick the right reference before reviewing

Classify the incoming request and read references in this order:

1. **Request names a rule code** (e.g. "does this violate R.20?", "apply
   I.11 here").
   - Read `references/rules-index.md`.
   - Follow the link to the owning section file.
   - Optionally read the matching theme if the rule is cross-cutting.

2. **Request names a section or rule family** (e.g. "review functions",
   "check resource-management", "audit this for concurrency rules").
   - Read `references/sections/<slug>.md` directly (see the slug list above).
   - Optionally read 1–3 linked themes from the section's "Related Themes"
     block.

3. **Request names a theme** (e.g. "review for safety", "concurrency-only
   pass", "const-correctness audit", "modernization review").
   - Read `references/themes/<slug>.md`.
   - Then read each section slug listed in its "Section Coverage" block as
     needed.

4. **Request is about support material** (Profiles, GSL, FAQ, appendices,
   glossary, modernization, tooling, legacy C).
   - Start from `references/index.md` under "Supporting Sections" /
     "Appendices and Back Matter".
   - Read the matching section file (`pro-profiles.md`,
     `gsl-guidelines-support-library.md`, `faq-...md`, `appendix-b-...md`,
     `appendix-d-...md`, `glossary.md`, etc.).

5. **Request is broad or unclassified** ("review this against the Core
   Guidelines", "what Core Guidelines rules does this code touch?").
   - Read `references/index.md` first to pick candidate sections.
   - Then use `references/metadata/library.json` to narrow by `theme_slugs`
     and `rule_count`.
   - Finally read the selected `sections/<slug>.md` and any matching
     `themes/<slug>.md`.

Do not load all sections speculatively. Load the 1–3 references the request
actually points at, review against those, and only widen scope if evidence
demands it.

## Review procedure

For a concrete C++ diff, file, or code excerpt under review:

1. **Scope the code.** Identify the constructs present — functions,
   classes, templates, resource handles, concurrent state, error paths,
   C-style idioms, stdlib or GSL usage. That determines which sections and
   themes matter.
2. **Pick references** using the routing above. Prefer the fewest references
   that cover the surface area of the code.
3. **Cite by rule code.** For each finding, name the rule code from
   `rules-index.md` (e.g. `I.11`, `R.20`, `CP.2`, `Per.3`) and quote or
   paraphrase the rule from `sections/<slug>.md`.
4. **Locate in the code.** Give evidence as `file:line` (or a diff hunk
   range) from the reviewed code, not from the Core Guidelines references.
5. **Separate severity.** Distinguish `blocker` (would corrupt state, leak
   a resource, race, violate an invariant, or cause UB) from `concern`
   (would bite under change or scale) from `nit` (style / preference).
6. **Propose a reshape.** For each blocker or concern, say what the code
   should look like to satisfy the cited rule. Keep the reshape grounded
   in the snapshot — do not invent rules.

## Output shape

A verdict scoped to the review target:

- **STATUS**: aligned / at-risk / violates
- **Findings**: numbered list; each item has:
  - **Rule**: code + short title, cited as
    `references/sections/<slug>.md#<anchor>` or `rules-index.md` entry.
  - **Theme**: (optional) one of the 15 theme slugs when the finding is
    cross-cutting.
  - **Severity**: blocker / concern / nit.
  - **Evidence**: `file:line` in the reviewed code.
  - **Reshape**: the rule-conformant alternative.
- **References read**: list the exact reference files consulted, so the
  verdict is reproducible against the pinned snapshot.

## Source discipline

- Answer only from files under `references/` beside this skill.
- Never cite the live `isocpp.github.io/CppCoreGuidelines` URL as the
  authority — the pinned local SHA256 in `references/index.md` is the
  authority.
- If the code touches a rule that is not present in the local snapshot
  (e.g. a very recent draft rule), say so explicitly. Do not fabricate.
- Do not invent rule codes. If a rule code is not in
  `references/rules-index.md`, flag it as unknown rather than guess.

## What this skill does **not** do

- It does not implement fixes. For refactors, pair this review with the
  implementer agent of the target language/runtime (e.g. `c-systems-implementer`,
  `rust-systems-implementer`, `go-systems-implementer`) — this skill only
  produces the cited verdict.
- It does not rebuild the snapshot. The references are a pinned build
  artifact; regenerating from source HTML is a separate pipeline and is
  not part of this skill.
- It does not cover non-C++ code. For Rust hot paths use
  `dsp-rust-hot-path`; for Go module layout use `go-module-layout`.

## Related

- `sel4-systems-reviewer`, `sel4-single-file-reviewer` — C systems review
  for seL4/Microkit/LionsOS; compose this skill's Core Guidelines findings
  into the broader seL4 verdict.
- `c-systems-implementer` — to apply the reshapes proposed here.
- `dsp-rust-hot-path`, `go-module-layout` — non-C++ counterpart reviewers.
