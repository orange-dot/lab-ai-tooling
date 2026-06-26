# Task Recipes

## Recipe: tiny generation prompt

For prompts like:

```text
write me a simple queue in go
```

Bias toward:

- one concrete type if needed
- plain methods or functions
- `package main` only when a full program is requested
- standard library only
- no interface unless the prompt needs one

Ask yourself:

- is this tighter than a tutorial answer
- did I add any moving part only to look more professional
- would a Go programmer remove half of this on review

## Recipe: rewrite bloated Go

When rewriting:

1. remove fake layers and unused abstractions
2. collapse interfaces that do not protect a real boundary
3. reduce package and helper sprawl
4. normalize to standard-library-first choices
5. simplify error flow
6. trim concurrency that is not buying anything real

## Recipe: compare two answers

Use this review frame:

- Which answer obeys the prompt more closely?
- Which answer has less ceremony?
- Which answer is more standard-library-first?
- Which answer keeps package shape smaller?
- Which answer avoids unnecessary interfaces?
- Which answer uses `context` and concurrency only where justified?

## Recipe: strengthen a full program

When the user wants a full standalone program, it is still acceptable to keep it small.

Prefer:

- `package main`
- small imports
- direct control flow
- explicit errors
- small helper functions only when they reduce repetition or sharpen responsibility

Do not add:

- internal package trees
- config frameworks
- interface layers
- worker pools or channels unless the prompt clearly needs concurrency

## Recipe: shape a small CLI

Prefer:

- `flag` when enough
- direct `os.Args` parsing when the prompt is tiny
- one file or a very small package set
- obvious exit paths and error messages

Avoid:

- command frameworks for small tasks
- abstraction around trivial I/O

## Recipe: shape a small HTTP handler or service

Prefer:

- `net/http`
- direct handler functions or small handler types
- clear request boundaries
- `context.Context` only where request lifetime or downstream cancellation matters

Avoid:

- framework import without a strong reason
- service/repository layering for tiny handlers
- interface forests around storage or transport in toy prompts

## Recipe: shape a concurrency answer

Prefer:

- concurrency only when the prompt or workload actually benefits
- the smallest pattern that solves the problem
- explicit shutdown and error handling when goroutines are introduced

Ask yourself:

- would synchronous code be enough here
- is the channel coordinating real work or just performing Go-ness
- who owns cancellation and cleanup

## Recipe: review a library or package answer

Use this frame:

- Is the exported surface smaller than the internal surface?
- Are package boundaries obvious and earned?
- Are interfaces consumer-shaped instead of producer-shaped?
- Did the author keep dependencies and ceremony low?
- Does the package feel easy to read from top to bottom?
