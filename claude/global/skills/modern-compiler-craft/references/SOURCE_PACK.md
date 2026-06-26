# Source Pack — Modern Compiler Craft

Everything lives in the lab at `${LAB_ROOT}`. Absolute paths below.
If a path is missing on this machine, fall back to the PDFs at the bottom.

## Holub — Compiler Design in C (architecture, algorithms, reference code)

Extracted library (routing docs, not full text):

- index: `${LAB_ROOT}/plugins/compiler-design-in-c/references/index.md`
- sections: `${LAB_ROOT}/plugins/compiler-design-in-c/references/sections/`
  (`chapter-01-basic-concepts` … `chapter-07-optimization-strategies`,
  `appendix-a-support-functions` … `appendix-f-c-code-summary`, `preface`, `back-matter`)
- themes: `${LAB_ROOT}/plugins/compiler-design-in-c/references/themes/`
  (`scanner-and-automata`, `grammar-and-parsing`, `compiler-generators`,
  `ir-vm-and-codegen`, `optimization`, `support-runtime-and-porting`,
  `c-compiler-implementation`, `source-navigation`)
- companion source map: `${LAB_ROOT}/plugins/compiler-design-in-c/references/source-map.md`

Book text on demand (PDF pages, not book pages):

```
python3 ${LAB_ROOT}/plugins/compiler-design-in-c/scripts/read_pages.py <start> [end]
```

**Page rule: book page N = PDF page N + 18.** The book is All-Rights-Reserved (© 1990
Allen Holub, distributed free from holub.com): extract narrow ranges, summarize, cite
book pages — do not reproduce long passages.

High-signal page ranges (PDF pages, converted):

- Thompson's construction → subset construction → DFA minimization: 99–164 (book 81–146)
- FIRST/FOLLOW/SELECT and LL(1) tables: 231–236 (book 213–218); grammar surgery
  (left factoring, ambiguity, left recursion): 236–247 (book 218–229)
- How bottom-up parsing works + LR/SLR/LALR table construction: 355–393 (book 337–375)
- C-code virtual machine (the IR): 467–496 (book 449–478)
- Symbol tables and type representation: 496–527 (book 478–509)
- Expression codegen — temporaries, lvalues/rvalues: 590–655 (book 572–637)
- Peephole and structural optimization: 675–696 (book 657–678)

## Holub — companion source (real implementations)

Clone: `${LAB_ROOT}/workspace/research/CompilerDesignInC`

- `compiler/SRC/COMPILER/LEX` — the LEX implementation
- `compiler/SRC/COMPILER/PARSER` — LLama/occs internals (with `compiler/LIB/LLAMA.PAR`,
  `compiler/LIB/OCCS.PAR` driver templates)
- `compiler/SRC/COMPILER/C` — the Chapter 6 C-subset compiler
- `compiler/SRC/TOOLS`, `compiler/LIB` — support library and tool sources
- `compiler/WORK` — small examples and exercises

To find a symbol by name, use `source-map.md` above, or the book's symbol cross-reference
(book pages 913–924 → PDF 931–942). Expect MS-DOS-era build assumptions; never promise a
clean modern build without a porting pass.

## Gustedt — Modern C (implementation discipline)

- index: `${LAB_ROOT}/plugins/modern-c-library/references/index.md`
- sections: `${LAB_ROOT}/plugins/modern-c-library/references/sections/`

Highest-signal chapters for compiler work:

- `chapter-05-basic-values-and-data.md` — values, conversions, initializers
- `chapter-06-derived-data-types.md` — arrays, opaque pointers, structs, aliases
- `chapter-10-organization-and-documentation.md` — interface/implementation split
- `chapter-11-pointers.md` — pointer discipline, function pointers (action tables)
- `chapter-12-the-c-memory-model.md` — effective types, alignment (IR buffers, arenas)
- `chapter-13-storage.md` — malloc discipline, lifetime, init-at-declaration
- `chapter-16-performance.md` — inline, restrict, measurement (before "optimizing")
- `chapter-17-function-like-macros.md` — token-list X-macros done safely
- `takeaways.md` — the whole book as a cheat sheet

## Related tooling

- `modern-c-writer` skill (global) — pure C style/taste questions without compiler shape.
- Plugin skills (when `compiler-design-in-c` plugin is installed): chapter/theme routers,
  `source-navigation`, and `modern-c-compiler-engineering` — the in-plugin sibling of this
  skill. Keep guidance consistent with it; this global skill carries the distilled
  modernization map and recipes.
- Agents: `c-systems-implementer`, `modern-c-gustedt-writer` for delegated implementation.
- PDFs (last resort): `${LAB_ROOT}/compilerDesignInC.pdf` (986 pages,
  scanned + OCR text layer — expect noise like `LEX`→`UX`),
  `${LAB_ROOT}/modernC.pdf`.
