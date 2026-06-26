---
name: "modern-compiler-craft"
description: "Use when writing, reviewing, or modernizing compiler/interpreter components in C — lexers, tokenizers, recursive-descent or table-driven parsers (LL(1)/LALR), symbol tables, intermediate code, stack-VM code generation, peephole optimizers — or when porting 1990s-era compiler C (Holub style) to modern C (C23). Combines Compiler Design in C architecture with Modern C discipline."
---

# Modern Compiler Craft

Write compiler-shaped C with Holub's architecture and Gustedt's discipline.

Holub (*Compiler Design in C*, 1990) supplies the phase structure, the algorithms, and
working reference code. Gustedt (*Modern C*, 3rd ed., C23) supplies the implementation
discipline. When the two conflict, keep the compiler idea and modernize the C shape.

## Use this skill for

- new compiler/interpreter components: lexers, parsers, symbol tables, IR, codegen, optimizers
- modernizing 1990s-era compiler C (K&R interfaces, global yy-state, segment-era assumptions)
- reviewing compiler C for correctness, reentrancy, and memory discipline
- grounding compiler-architecture claims in the actual book and companion source

## Default stance

Smallest correct component. C23 by default (C17 fallback when the toolchain demands it).
Reentrant by default: no globals, state lives in a context struct. Tables are
`static const`. Generated code may be ugly; hand-written code may not.

## Primary workflow

1. Classify the task:
   - **new component** → follow the matching recipe in `references/COMPILER_RECIPES.md`
   - **modernize legacy** → apply `references/MODERNIZATION_MAP.md`
   - **deep grounding needed** (book text, companion source, Modern C chapters) →
     `references/SOURCE_PACK.md`
   - **pure C style question, no compiler shape** → defer to the `modern-c-writer` skill
2. Keep only the structure that earns its keep — a lexer for one toy grammar does not
   need a generator; a real grammar does not need a hand-rolled parser when tables fit.
3. Cite Holub by book page when grounding claims (book page N = PDF page N + 18).

## Review mode

Review in this order, and say which layer a finding belongs to:

1. **Algorithmic fidelity** — does the FIRST/FOLLOW, closure, or codegen logic match the
   book's algorithm where it claims to?
2. **Reentrancy and state** — hidden globals, static buffers, non-reentrant phases.
3. **Memory discipline** — ownership, bounds, allocation failure paths.
4. **Portability** — type-width, signedness, and alignment assumptions.
5. **Taste** — naming, structure, ceremony (apply `modern-c-writer` standards here).

## Non-negotiables

- Prototypes everywhere; `main(void)`; no implicit int.
- Initialize at declaration; designated initializers for table and struct setup.
- No global parser/lexer state unless generated-table interop forces it — then say so.
- Checked allocation; no `gets`; no unbounded `sprintf`/`strcpy`.
- Errors are return values by default; `setjmp`/`longjmp` only with an explicit reason.
- Do not paste large verbatim book passages into answers; summarize and cite page ranges.

## Output expectations

- Lead with code; keep prose brief.
- State assumptions only when they change the design (grammar class, token width, IR shape).
- For modernization work, show old → new for the load-bearing lines, not the whole file.

## References

Open only what you need:

- source locations and page math: `references/SOURCE_PACK.md`
- legacy-idiom conversions: `references/MODERNIZATION_MAP.md`
- component recipes: `references/COMPILER_RECIPES.md`
