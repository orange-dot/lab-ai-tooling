# Taste Rules

These are the rules this skill is trying to teach.

## Tiny prompt rules

- Small prompt means small Go answer.
- Do not add reusable infrastructure unless the prompt earns it.
- Do not add banners, tutorial narration, or decorative comments without a reason.
- Do not turn a one-function task into a package architecture exercise.

## Core Go shape rules

- Prefer direct control flow.
- Prefer concrete types and plain functions over interfaces.
- Prefer the standard library first.
- Prefer obvious ownership and state over clever indirection.
- Prefer small exported surfaces.

## Package and API rules

- Keep standalone tools in `package main` unless a real reusable package boundary appears.
- Do not split packages by concept alone; split when responsibility and reuse justify it.
- Do not add constructors, config structs, or option patterns for tiny tasks.
- Keep exported names to the minimum needed by the actual consumer.

## Interface rules

- Do not create an interface at the producer side "just in case."
- Do not invent interfaces only to make tests look sophisticated.
- Introduce an interface when there is a real substitution boundary or multiple concrete consumers.
- Prefer accepting behavior through small concrete dependencies before abstracting.

## Error rules

- Prefer explicit error returns over hidden policy.
- Keep error flow local and readable.
- Wrap errors when the extra context materially helps.
- Do not build elaborate error taxonomies for small programs.

## Context rules

- Use `context.Context` at request, process, network, or cancellation boundaries.
- Do not thread `context.Context` through helpers that do not own time, I/O, or cancellation.
- Do not add `context.Context` because "production code should have it."

## Concurrency rules

- Concurrency is a first-class part of Go, but it must earn its place in the answer.
- Do not spawn a goroutine without a clear ownership, shutdown, and error story.
- Channels are for coordination, not decoration.
- Prefer synchronous code until concurrency buys something real.
- Prefer the simplest synchronization primitive that fits the job.
- Do not let concurrency machinery dominate a small answer.

## Testing rules

- Prefer table-driven tests when cases are naturally tabular.
- Keep test harness proportional to the code under test.
- Do not invent interfaces or mocking layers only for tests.
- Prefer direct tests against real behavior when the surface is small.

## Review order

When comparing two answers, review in this order:

1. Did the answer obey the prompt?
2. Is the structure proportional to the task?
3. Did it stay standard-library-first?
4. Are package boundaries earned?
5. Are interfaces earned?
6. Are `context` and concurrency earned?
7. Does the result feel like real Go instead of imported architecture habits?

## Anti-patterns

- Java-in-Go
- interface-first design
- package-per-concept sprawl
- config and options overkill
- `context` cargo cult
- goroutine and channel theater
- tests built around invented abstractions
- dependency grab for tasks the standard library already covers
