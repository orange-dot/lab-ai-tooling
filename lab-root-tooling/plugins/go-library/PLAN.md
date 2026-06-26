# Go Library Plugin Plan

## Status

Implemented.

`plugins/go-library/sources/` is now the canonical local book source directory.
The plugin now includes `.codex-plugin/`, `scripts/build_library.py`,
generated `references/`, and generated `skills/`.
It is registered in `.agents/plugins/marketplace.json` as a local
`Developer Tools` plugin.

The first implementation run extracted all four PDFs with `pdftotext -layout`.
No PDF required OCR. The generator stops before writing generated outputs if any
source fails SHA256, page-count, extraction, or OCR-content gates.

## Goal

Create a local Codex plugin named `go-library`, modeled after
`modern-c-library`, with Go references organized by:

- one primary learning chapter spine from `Learning Go`
- local book overlays for deeper coverage
- selected official `go.dev` overlays for language, toolchain, module, testing,
  security, compatibility, and standard-library reference topics

The plugin should be useful for routing Go questions to focused local
references without creating four parallel book hierarchies.

## Key Decisions

### Plugin identity

- Plugin name: `go-library`
- Display direction: Go reference plugin with chapter navigation plus thematic
  overlays from local books and official Go documentation.
- Model plugin: `plugins/modern-c-library`.

### Source architecture

- `Learning Go` is the only v1 chapter spine.
- `Pro Go`, `Mastering Go`, and `Distributed Services with Go` are thematic
  overlays, not separate chapter trees.
- `go.dev` remains an official overlay source.
- Do not add `Effective Go` or `The Go Programming Language` in v1.
- Do not create duplicate chapter hierarchies for official docs.

### Learning Go edition note

The old plan said `Learning Go, 2nd Edition`. The local source is the 2021
O'Reilly PDF titled `Learning Go`, so the implementation must not claim 2nd
Edition unless the source file is replaced later.

### Naming constraint

All `plugin:skill` names must stay below 64 characters.

Current longest planned names:

- `go-library:theme-types-interfaces-generics` = 43
- `go-library:theme-services-grpc-observability` = 44
- `go-library:theme-stdlib-io-http-json` = 36
- `go-library:theme-concurrency-context` = 36

## Source Manifest

The build script must treat these local PDFs as the source inventory and compute
the same SHA256 values into `references/metadata/library.json`.

| Role | Title | File | Pages | SHA256 |
| --- | --- | --- | ---: | --- |
| spine | Learning Go | `sources/Jon Bodner - Learning Go_ An Idiomatic Approach to Real-World Go Programming-O'Reilly Media (2021).pdf` | 374 | `5bfbfeceec246f3f338437acd0ee552f0d6a0cc4364aab86a4fb63a3ef97a516` |
| depth-overlay | Pro Go | `sources/Adam Freeman - Pro Go_ The Complete Guide to Programming Reliable and Efficient Software Using Golang-Apress.pdf` | 1078 | `469e62e0b8e374efe84022ab9db629b7782a9b2d7cabf59a5ceba4a0a99d4051` |
| systems-overlay | Mastering Go, 3rd Edition | `sources/Mihalis Tsoukalos - Mastering Go_ Harness the power of Go to build professional utilities and concurrent servers and services, 3rd Edition-Packt Publishing (2021).pdf` | 683 | `1b172659563f73d679eb1b64e02b09faa75f3d31befcaecd05ead9d6119cef4f` |
| distributed-overlay | Distributed Services with Go | `sources/Travis Jeffery - Distributed Services with Go_ Your Guide to Reliable, Scalable, and Maintainable Systems-Pragmatic Bookshelf (2021).pdf` | 245 | `2540442427086914d55a0cfcb760e5a383af9cedf84dd02bbfa733fc8bf87d94` |
| official-overlay | go.dev | curated official Go documentation URLs | n/a | n/a |

`go.dev` material is represented in metadata with URL, title, topic,
`retrieval_mode: "url-catalog-only"`, `retrieved_on: null`, and
`cataloged_on`. Generated references clearly separate official URL routing from
book-derived local content.

## Generated Layout

```text
plugins/go-library/
├── PLAN.md
├── .codex-plugin/
│   └── plugin.json
├── sources/
│   ├── Adam Freeman - Pro Go_ ... .pdf
│   ├── Jon Bodner - Learning Go_ ... .pdf
│   ├── Mihalis Tsoukalos - Mastering Go_ ... .pdf
│   └── Travis Jeffery - Distributed Services with Go_ ... .pdf
├── references/
│   ├── index.md
│   ├── metadata/
│   │   └── library.json
│   ├── sources/
│   │   ├── distributed-services-go.md
│   │   ├── learning-go.md
│   │   ├── mastering-go.md
│   │   └── pro-go.md
│   ├── sections/
│   │   ├── front-matter.md
│   │   ├── ch01-setup-env.md
│   │   ├── ch02-types-decls.md
│   │   ├── ch03-composite-types.md
│   │   ├── ch04-control-flow.md
│   │   ├── ch05-functions.md
│   │   ├── ch06-pointers.md
│   │   ├── ch07-types-methods-ifaces.md
│   │   ├── ch08-errors.md
│   │   ├── ch09-modules-packages.md
│   │   ├── ch10-concurrency.md
│   │   ├── ch11-stdlib.md
│   │   ├── ch12-context.md
│   │   ├── ch13-testing.md
│   │   ├── ch14-reflect-unsafe-cgo.md
│   │   ├── ch15-generics.md
│   │   └── back-matter.md
│   └── themes/
│       ├── theme-lang-spec.md
│       ├── theme-modules-workspaces.md
│       ├── theme-tooling-build.md
│       ├── theme-types-interfaces-generics.md
│       ├── theme-errors-testing.md
│       ├── theme-concurrency-context.md
│       ├── theme-stdlib-io-http-json.md
│       ├── theme-services-grpc-observability.md
│       ├── theme-distributed-systems.md
│       └── theme-security-compat.md
├── scripts/
│   └── build_library.py
└── skills/
    ├── front-matter/
    ├── ch01-setup-env/
    ├── ch02-types-decls/
    ├── ch03-composite-types/
    ├── ch04-control-flow/
    ├── ch05-functions/
    ├── ch06-pointers/
    ├── ch07-types-methods-ifaces/
    ├── ch08-errors/
    ├── ch09-modules-packages/
    ├── ch10-concurrency/
    ├── ch11-stdlib/
    ├── ch12-context/
    ├── ch13-testing/
    ├── ch14-reflect-unsafe-cgo/
    ├── ch15-generics/
    ├── back-matter/
    ├── index/
    ├── reference-navigation/
    ├── theme-lang-spec/
    ├── theme-modules-workspaces/
    ├── theme-tooling-build/
    ├── theme-types-interfaces-generics/
    ├── theme-errors-testing/
    ├── theme-concurrency-context/
    ├── theme-stdlib-io-http-json/
    ├── theme-services-grpc-observability/
    ├── theme-distributed-systems/
    └── theme-security-compat/
```

## Chapter Spine

Generate section references and chapter skills from `Learning Go` only.
The actual local PDF has 15 chapters plus back matter, so the implemented spine
uses the book's real chapter order:

- `front-matter`
- `ch01-setup-env`
- `ch02-types-decls`
- `ch03-composite-types`
- `ch04-control-flow`
- `ch05-functions`
- `ch06-pointers`
- `ch07-types-methods-ifaces`
- `ch08-errors`
- `ch09-modules-packages`
- `ch10-concurrency`
- `ch11-stdlib`
- `ch12-context`
- `ch13-testing`
- `ch14-reflect-unsafe-cgo`
- `ch15-generics`
- `back-matter`

The build script uses explicit page-range data derived from the local PDF
headings and table of contents. This keeps rebuilds deterministic even when PDF
text extraction is noisy.

## Theme Overlays

Theme references combine local source coverage and official docs. Each theme
includes Learning Go spine links, keyword-ranked page links into all four local
source extracts, and official go.dev URL entries.

- `theme-lang-spec`: language spec, declarations, blocks, control flow, types,
  methods, interfaces, generics; official overlay from Go spec.
- `theme-modules-workspaces`: modules, packages, workspaces, versioning,
  dependency management; official overlay from go.dev module docs.
- `theme-tooling-build`: `go` command, build/test/vet/fmt, project layout,
  debugger/linter coverage.
- `theme-types-interfaces-generics`: type declarations, methods, interfaces,
  type sets, generic functions and data structures.
- `theme-errors-testing`: errors, wrapping, panic/recover boundaries, unit tests,
  fuzzing, benchmarks, table-driven tests.
- `theme-concurrency-context`: goroutines, channels, cancellation, context,
  worker patterns, synchronization.
- `theme-stdlib-io-http-json`: standard library coverage for IO, files, HTTP,
  JSON, time, regex, templates, and common utilities.
- `theme-services-grpc-observability`: service construction, gRPC, logging,
  metrics, tracing, config, and operational concerns.
- `theme-distributed-systems`: commit logs, protocol buffers, service discovery,
  replication, consensus-adjacent concepts, reliability patterns.
- `theme-security-compat`: TLS, auth, secure service operation, compatibility
  policy, unsafe/cgo boundaries, and migration concerns.

## Metadata Shape

`references/metadata/library.json` follows the `modern-c-library` pattern with
Go-specific source support:

- `plugin`: name, version, display title, description
- `sources[]`: source role, title, author, publisher, year, path, pages, sha256
- `official_sources[]`: go.dev URL, title, topic, URL-catalog retrieval mode,
  and catalog date
- `sections[]`: key, slug, display title, kind, source role, source title,
  page range, summary, reference path, skill path
- `themes[]`: slug, title, summary, keywords, source roles, source refs,
  reference path, skill path
- `skills`: chapter, theme, and navigation skill mappings

## Build Script Requirements

`scripts/build_library.py` implements these behaviors:

- fail fast if any local source PDF is missing or has the wrong SHA256
- fail fast before writing generated files if any source appears to require OCR
- generate `references/sections/*.md` from the `Learning Go` spine
- generate `references/sources/*.md` as full local extracts for each PDF source
- generate `references/themes/*.md` from curated theme definitions and source
  keyword-ranked source page links
- generate `references/index.md`
- generate `references/metadata/library.json`
- generate `skills/*/SKILL.md`
- preserve deterministic ordering and stable file names
- keep generated skill descriptions short enough for plugin discovery

Do not make the build script depend on network access for local PDF extraction.
If go.dev content is fetched during implementation, generated metadata must pin
the retrieval date and source URL.

## Implementation Results

### Phase 1: Scaffold

- Add `.codex-plugin/plugin.json`.
- Add initial `scripts/build_library.py`.
- Encode the source manifest and planned section/theme definitions.
- Done.

### Phase 2: Spine extraction

- Extract and normalize `Learning Go` chapters into `references/sections/`.
- Generate chapter skill files for each section.
- Generate `references/index.md` with chapter navigation.
- Done.

### Phase 3: Overlay extraction

- Add theme definitions for local overlays from `Pro Go`, `Mastering Go`, and
  `Distributed Services with Go`.
- Add official `go.dev` references by curated URL and topic.
- Generate `references/themes/` and theme skills.
- Done.

### Phase 4: Metadata and navigation

- Generate `references/metadata/library.json`.
- Add `reference-navigation` skill.
- Ensure `index` skill routes users to chapter or theme skills.
- Done.

### Phase 5: Validation

- Validate plugin manifest shape.
- Validate every metadata reference path exists.
- Validate every skill path exists.
- Validate every `go-library:<skill>` name is below 64 characters.
- Smoke-test routing against representative Go questions.
- Structural validation done; manual routing smoke remains optional follow-up.

## Test Plan

- Run `python3 plugins/go-library/scripts/build_library.py` from repo root.
- Re-run it and confirm generated outputs are deterministic:
  `707dd7d3dc9a9ebfcca1341232e797e212fca2672e341dc8378ed0de559cf9e2`.
- Validate all four PDF source hashes match the manifest. Done.
- Validate section and theme counts in `library.json`: 4 sources, 17 sections,
  10 themes, 29 skills. Done.
- Validate every section/theme/source has a matching reference file and skill
  file. Done.
- Validate skill names are below 64 characters. Done.
- Validate `.codex-plugin/plugin.json` and `references/metadata/library.json`
  parse as JSON. Done.
- Inspect generated `references/index.md` for source catalog, chapter spine, and
  theme map. Done.
- Smoke-test with questions about:
  - basic syntax and declarations
  - modules and workspaces
  - errors and table-driven tests
  - concurrency and context cancellation
  - HTTP/JSON standard library usage
  - gRPC services and observability
  - distributed service reliability
  - Go spec or compatibility policy

## Explicit Non-Goals For V1

- No second book chapter tree.
- No `Effective Go` source.
- No `The Go Programming Language` source.
- No separate go.dev chapter hierarchy.
- No network dependency for local PDF build steps.
- No claim that the local `Learning Go` PDF is 2nd Edition.
