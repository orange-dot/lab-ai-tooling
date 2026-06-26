# Go Shape Rules

Use this file for questions that are not about syntax, but about when Go structure has been earned.

## When to stay in `package main`

Stay in `package main` when:

- the user wants a standalone tool or example
- reuse is not part of the prompt
- splitting code would mostly create ceremony

Move code out only when:

- multiple files or callers need a real reusable package
- an internal boundary is clearer with a separate package
- tests and API shape become easier because the boundary is real, not decorative

## When to create a new package

Create a new package when:

- responsibility becomes distinct and persistent
- the exported API is small and meaningful
- reuse is likely inside the same module or across binaries

Do not create a new package when:

- the split only mirrors nouns in the domain
- the code is still tiny
- the package would export almost everything just to function

## When to add an interface

Add an interface when:

- multiple implementations really exist or are imminent
- the consumer owns the abstraction boundary
- testing or integration genuinely benefits from substitutability

Do not add an interface when:

- there is only one concrete implementation
- the interface exists only for mocks
- the package that provides the concrete type also provides the interface "just in case"

## When to use `context.Context`

Use `context.Context` when:

- the function is at a network, request, process, or cancellation boundary
- downstream work may block, time out, or be canceled
- API conventions in the standard library make it a natural part of the call

Do not use it when:

- the function is a pure helper
- the function does not own I/O, waiting, or cancellation
- it would just be threaded through to look more serious

## When to introduce concurrency

Introduce concurrency when:

- the problem involves parallel I/O or independent work
- responsiveness or throughput materially improves
- ownership, cleanup, and error behavior remain explainable

Do not introduce concurrency when:

- synchronous code is already clear and sufficient
- the answer becomes harder to reason about than the original problem
- channels or goroutines appear only because the author wants to showcase Go

## When to prefer channels vs sync primitives

Prefer channels when:

- coordination and handoff are central to the problem
- message flow is the natural model

Prefer `sync` primitives when:

- shared state protection is the real issue
- channels would only obscure a simpler lock or wait-group story

## When table-driven tests fit

Prefer table-driven tests when:

- multiple cases share the same setup and assertion shape
- the behavior varies by compact inputs and outputs

Avoid forcing table-driven tests when:

- each case needs unique narrative setup
- the table makes the test harder to read than separate test cases
