---
name: "modern-c-compiler-engineering"
description: "Use when the user wants compiler-building guidance that combines Holub's Compiler Design in C book/source with Modern C principles, especially for implementing or modernizing scanners, parsers, parser generators, symbol tables, IR/VM/codegen, optimization, or support libraries in C."
---

# Modern C Compiler Engineering

Use this skill to combine the compiler-engineering story from Holub with current C practice from the local Modern C plugin.

Read these references in order:

- `../../references/index.md`
- `../../references/source-map.md`
- the narrow section or theme reference that matches the compiler topic
- Modern C references named by that section or theme

Execution rule:

1. Use Holub for compiler architecture, algorithms, data-flow between phases, and concrete companion source examples.
2. Use the cloned source for file-level claims and code reading.
3. Use Modern C for implementation discipline: interfaces, storage duration, memory model, failure handling, portability, macros, generic programming, and organization.
4. When Holub-era C conflicts with modern practice, keep the compiler idea and explicitly propose the modernized C shape.

Useful Modern C anchors in this lab:

- `${LAB_ROOT}/plugins/modern-c-library/references/themes/functions-libraries-and-program-organization.md`
- `${LAB_ROOT}/plugins/modern-c-library/references/themes/pointers-memory-and-storage.md`
- `${LAB_ROOT}/plugins/modern-c-library/references/themes/text-io-and-failure-handling.md`
- `${LAB_ROOT}/plugins/modern-c-library/references/themes/performance-macros-and-generic-programming.md`

Avoid large verbatim excerpts from the PDF. Extract only narrow page ranges with `../../scripts/read_pages.py`, then summarize with page references.
