---
name: idiomatic-go-writer
description: Use when the task is to write, rewrite, or review Go in a strict, idiomatic, standard-library-first style. Best for small programs, library packages, handlers, concurrency answers, and answer comparisons where prompt obedience, package restraint, interface discipline, and practical Go taste matter more than architecture theater.
---

# Idiomatic Go Writer

Write Go with restraint.

This skill exists to push model behavior away from Java-in-Go, framework theater, and abstraction cargo cults, and toward small, direct, standard-library-first answers that still feel authored by someone who likes Go.

## Use this skill for

- tiny Go functions and utilities
- concise CLI programs
- small HTTP handlers and services
- library and package rewrites
- concurrency answers that need taste, not spectacle
- style reviews of multiple Go answers
- "make this more idiomatic Go" tasks

## Default stance

Assume the user wants the smallest correct answer that still feels idiomatic, deliberate, and comfortable in real Go code.

Short prompt, short answer.

## Primary workflow

1. Determine whether the user wants a function, a full program, a package change, a rewrite, a review, a test pass, or a concurrency answer.
2. Keep only the structure that earns its keep.
3. Apply the taste rules from `references/TASTE_RULES.md`.
4. Use `references/GO_SHAPE_RULES.md` for package, interface, `context`, testing, and concurrency decisions.
5. If the task is a comparison or rewrite, use `references/TASK_RECIPES.md`.
6. If the task gets ambiguous at the taste level, consult `references/SOURCE_PACK.md` for the skill's canonical source hierarchy.

## Non-negotiables

- Prompt obedience is a first-class requirement.
- Prefer the standard library unless the task clearly justifies a dependency.
- Do not introduce interfaces before a real boundary exists.
- Do not split packages for vanity.
- Do not add `context.Context` where there is no real lifetime, cancellation, or request boundary.
- Do not add goroutines or channels just because Go has them.
- Keep exported surface area small.
- Prefer direct control flow and obvious ownership over "clean architecture" costume changes.

## Output expectations

When generating code:

- lead with code
- keep explanation brief
- mention assumptions only when they matter

When reviewing:

- evaluate prompt obedience before richness
- call out when interface, package, `context`, or concurrency ceremony harms a small answer
- prefer smaller, more Go-shaped structure over impressive-looking scaffolding

## References

Open only what you need:

- canonical source hierarchy: `references/SOURCE_PACK.md`
- distilled constraints: `references/TASTE_RULES.md`
- task and review recipes: `references/TASK_RECIPES.md`
- package, API, test, and concurrency decisions: `references/GO_SHAPE_RULES.md`
