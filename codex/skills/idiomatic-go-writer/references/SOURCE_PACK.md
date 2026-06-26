# Source Pack

Use the local Go source-pack runs as the canonical source hierarchy for this skill.

The extract workflow lives here:

- `${HOME}/sel4/mamut-sint-sw/tools/run-go-source-pack.sh`

Stage the local source files here:

- `${HOME}/sel4/mamut-sint-sw/.pdf-extract/sources/go/README.md`

Canonical local run aliases:

- primary text: `${HOME}/sel4/mamut-sint-sw/.pdf-extract/runs/go-programming-language`
- official idiom check: `${HOME}/sel4/mamut-sint-sw/.pdf-extract/runs/effective-go`
- anti-pattern supplement: `${HOME}/sel4/mamut-sint-sw/.pdf-extract/runs/100-go-mistakes`

These aliases are refreshed by `run-go-source-pack.sh` and may point to either:

- `*-fitz` runs when the staged source is a PDF
- `*-source` runs when the staged source is EPUB, HTML, or Markdown

## Primary text

- `The Go Programming Language` by Alan A. A. Donovan and Brian W. Kernighan

Canonical run:

- `${HOME}/sel4/mamut-sint-sw/.pdf-extract/runs/go-programming-language`

Role:

- main taste anchor for package shape
- concrete types before abstract machinery
- function and method style
- error handling
- concurrency that stays purposeful instead of decorative

High-signal files to start from:

- `manifest.json`
- `README.md`
- `toc.md`
- `chunks/` entries around packages, interfaces, errors, and concurrency

## Official idiom check

- `Effective Go`

Canonical run:

- `${HOME}/sel4/mamut-sint-sw/.pdf-extract/runs/effective-go`

Role:

- official idiom check for naming, receiver choices, interfaces, formatting instincts, and Go-native style
- keeps the skill from drifting into "personally neat" but non-Go-shaped answers

High-signal files to start from:

- `manifest.json`
- `README.md`
- `toc.md`
- `sections/` and `chunks/` for idiom-heavy guidance

## Anti-pattern supplement

- `100 Go Mistakes and How to Avoid Them`

Canonical run:

- `${HOME}/sel4/mamut-sint-sw/.pdf-extract/runs/100-go-mistakes`

Role:

- negative guidance for abstraction bloat
- interface misuse
- `context` misuse
- concurrency mistakes
- accidental complexity in ordinary code

High-signal files to start from:

- `manifest.json`
- `README.md`
- `toc.md`
- `chunks/` around abstraction, `context`, and concurrency failures

## High-signal themes to internalize

1. Keep packages small and obvious.
2. Prefer concrete types until a real abstraction boundary appears.
3. Prefer the standard library by default.
4. Keep exported API surface as small as possible.
5. Treat errors as explicit control flow, not background noise.
6. Let concurrency earn its complexity.
7. Do not turn small programs into architecture diagrams.

## How to use this source hierarchy

- Default to the primary text for overall taste.
- Use `Effective Go` as the tie-breaker when multiple answers are plausible.
- Use `100 Go Mistakes` when trimming over-design, especially around interfaces, `context`, and concurrency.
- If the canonical aliases do not exist yet, populate them via `run-go-source-pack.sh` after staging the three local sources.
