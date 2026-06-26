# Compiler Recipes — Modern Compiler Craft

Each recipe: when to use it, the steps, where to ground it. Holub ranges are PDF pages
for `read_pages.py` (book page = PDF − 18). Section/theme paths are in `SOURCE_PACK.md`.
Apply `MODERNIZATION_MAP.md` to everything you write.

## 1. Hand-written DFA lexer

**When:** small fixed token set, no generator wanted.
**Steps:** enumerate tokens → write the state transition function as a `switch` over a
state enum → context struct holds input slice, position, line; emit `{kind, lexeme, pos}`
tokens → longest-match plus keyword table after identifier match.
**Holub:** ch. 1 lexer (PDF 31–35), ch. 2 input systems (PDF 53–68).
**Gustedt:** ch. 5–6 (token struct, enums), ch. 11.
**Modern shape:** lexer is a pure function of its context struct; no `ungetc`-style
hidden state; EOF is a token, not a sentinel side effect.

## 2. Table-driven lexer (regex → NFA → DFA → tables)

**When:** many token classes, or you are building a LEX-like generator.
**Steps:** parse regexes (Thompson's construction) → NFA → subset construction → DFA →
minimize → emit `static const` transition tables (consider pair/row-column compression)
→ tiny interpreter loop over the tables.
**Holub:** ch. 2 PDF 99–164 (constructions, minimization, compression, tying together);
appendix D (PDF 830–853) for the LEX user model; companion `compiler/SRC/COMPILER/LEX`.
**Gustedt:** ch. 12 (table memory), ch. 17 if X-macro token lists.
**Modern shape:** generator and runtime are separate programs; emitted tables are
`const`; the interpreter is reentrant.

## 3. Recursive-descent parser (with precedence climbing)

**When:** the grammar is LL-ish and small-to-medium; the default for hand-written front ends.
**Steps:** one function per nonterminal; expression tier via precedence climbing instead
of one function per precedence level → parser struct holds lexer + current token +
error sink → panic-mode recovery on statement boundaries.
**Holub:** ch. 1 PDF 31–48 (the full small compiler), ch. 4 PDF 213–230.
**Gustedt:** ch. 7 (functions), ch. 15 analogues for failure handling.
**Modern shape:** no globals; `expect(tok)` returns a status, never `exit()`s;
AST nodes from an arena (map #13).

## 4. Table-driven LL(1) parser

**When:** grammar is LL(1) and you want data-driven dispatch or a LLama-like generator.
**Steps:** compute FIRST → FOLLOW → SELECT sets → reject/repair conflicts (left
factoring, recursion elimination) → build `table[nonterminal][token]` → push-down
automaton loop over an explicit stack.
**Holub:** ch. 4 PDF 231–247 (sets + grammar surgery), PDF 247–288 (LLama output model);
appendix E (PDF 854–906); companion `compiler/SRC/COMPILER/PARSER`, `compiler/LIB/LLAMA.PAR`.
**Gustedt:** ch. 6 (2-D table layout), ch. 13.
**Modern shape:** set computation is a separate testable module; the stack is bounded
and growable, overflow is a diagnosed error.

## 5. LALR(1) parser on precomputed tables

**When:** real expression/statement grammars; the occs/yacc model.
**Steps:** LR(0) items → closures and gotos → SLR, then LALR(1) lookaheads → action +
goto tables → driver loop with state stack and value stack → conflict report, not
silent default, when the grammar is not LALR(1).
**Holub:** ch. 5 PDF 355–393 (theory + tables), PDF 399–426 (occs internals); appendix E;
companion `compiler/SRC/COMPILER/PARSER/YYSTATE.C`, `compiler/LIB/OCCS.PAR`.
**Gustedt:** ch. 11 (function-pointer actions), ch. 12.
**Modern shape:** value stack is a typed union or tagged struct, not `int` punning;
the `yy*` boundary names live in one file (map #7).

## 6. Symbol table (hashing + scope chains)

**When:** any compiler past the toy stage.
**Steps:** hash table keyed by name → each entry chains scope-shadowed definitions →
scope push/pop is O(1) via per-scope lists → type representation as linked attribute
records (declarator chains) hanging off entries.
**Holub:** ch. 6 PDF 496–527 (requirements, structures, types); appendix A hashing
(PDF 728–741); companion `compiler/SRC/COMPILER/C`.
**Gustedt:** ch. 6, ch. 13 (lifetime of entries vs. arena).
**Modern shape:** the table owns its memory; lookups return `const` views; no global
"current scope" — the driver threads it.

## 7. Codegen to a stack-VM IR (C-code style)

**When:** you need observable, testable output before real machine code.
**Steps:** define the tiny VM contract (segments, stack, temporaries, call frame) →
walk the AST emitting directives → temporaries from a small allocator with lvalue/rvalue
discipline → emit as text first; it is diffable and golden-testable.
**Holub:** ch. 6 PDF 467–496 (the C-code VM), PDF 590–655 (expressions, temporaries,
lvalues/rvalues); appendix F (PDF 907–911) as the directive cheat sheet.
**Gustedt:** ch. 10 (emitter interface), ch. 14 (text output).
**Modern shape:** the emitter is an interface (struct of function pointers or a context
with `emit(ctx, fmt, ...)`), so tests can capture output without files.

## 8. Peephole optimizer pass

**When:** the IR is stable and measurably wasteful.
**Steps:** window over instruction sequences → pattern rules (strength reduction,
constant folding, dead store, jump-to-jump) → iterate to fixpoint with a change flag →
every rule has a before/after test case.
**Holub:** ch. 7 PDF 676–696.
**Gustedt:** ch. 16 (measure first).
**Modern shape:** rules as data (pattern table), not a wall of `if`s, once you pass a
handful; the pass never mutates across basic-block boundaries silently.

## 9. Modernize a Holub listing

**When:** lifting code from the book or companion source into a current project.
**Steps:** read the book section for intent first, then the source file →
inventory which MODERNIZATION_MAP entries apply → port the algorithm, not the text:
same data flow, modern interfaces → unit-test against examples from the book chapter →
state what behavior you intentionally changed (error handling, limits).
**Ground:** `source-map.md` to find the file; the matching chapter for intent;
symbol cross-reference (PDF 931–942) when you only have an identifier name.
**Modern shape:** the result should read as if written today — if a map entry was
skipped (e.g. kept `yy*` globals for table interop), the code comment says why.
