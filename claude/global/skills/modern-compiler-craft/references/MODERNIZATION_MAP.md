# Modernization Map — Holub 1990 idiom → Modern C (C23)

Keep the algorithm, modernize the shape. Apply when porting book listings, companion
source, or any 1990s-era compiler C. The right-hand side is the default; deviate only
with a stated reason.

**Generated-code exemption:** output *emitted by* a parser/lexer generator may keep
`goto`-dense, label-heavy shapes — that code is a build artifact. The generator itself
and all hand-written code follow the map.

## Interfaces and declarations

1. K&R parameter declarations (`f(a, b) int a; char *b;`) → prototypes in a header;
   definition signatures match exactly.
2. `int f()` empty parens → `int f(void)`; `main()` → `int main(void)`.
3. Implicit `int` (return types, K&R locals) → explicit types everywhere.
4. `extern` declarations scattered through `.c` files → one header per module with an
   include guard; the module's `.c` includes its own header first (Gustedt ch. 10).
5. `#define` object constants (`#define NAMEMAX 32`) → `enum` or C23 `constexpr`;
   keep macros only for conditional compilation and token pasting.

## State and reentrancy

6. Global lexer state (`yytext`, `yyleng`, `yylineno`, static input buffers) →
   a `struct lexer` passed by pointer; one instance per input stream.
7. Global parser state (value stack, state stack, `yylval`) → a `struct parser` owning
   its stacks; table interop may force fixed symbol names at the boundary — isolate
   them in one translation unit and say so.
8. Global symbol table → owned by the driver, passed to the phases that need it.
9. `setjmp`/`longjmp` error recovery → error enums returned through the call chain plus
   an error sink (count + first-error info) in the context struct. Panic-mode token
   skipping stays — but as explicit control flow.

## Memory and strings

10. Unchecked `malloc`/`calloc` → checked allocation that returns failure to the caller;
    no `exit()` from library code.
11. Fixed `char name[NAMEMAX]` with silent truncation → length-carrying slices
    (`char const *ptr` + `size_t len`) or checked copies; truncation is a diagnosed
    error, not a silent one.
12. `strcpy`/`strcat`/`sprintf` chains → `memcpy` with known lengths or `snprintf`;
    string building gets a small bounded-buffer helper.
13. Appendix A pools/arenas → still a good idea for AST and symbol nodes; make them
    typed, bounds-checked, and initialized with designated initializers
    (Gustedt ch. 12–13).

## Types and portability

14. 16-bit `int` assumptions, `far` pointers, segment arithmetic → `<stdint.h>`
    fixed-width types; sizes from `sizeof`, never from era folklore.
15. `char` used for byte data with signedness assumptions → `unsigned char` for bytes
    and character classes; explicit conversion at API edges.
16. Hand-rolled bitset words (`unsigned int` arrays, magic shifts) → `uint64_t` words,
    named constants, and a tiny set API (the Appendix A set module, modern dress).

## Control and structure

17. `register`, manual loop unrolling, pointer-vs-index folklore → delete; measure
    first (Gustedt ch. 16). Holub's own advice: get it right before making it fast.
18. Giant action-code blobs inside parser rules → small named functions called from
    the actions; actions stay one screen long.

## Tables and data

19. Writable parse/DFA tables in headers, included into multiple units → `static const`
    tables in one `.c` with a minimal accessor interface; compressed-table formats
    (pair/row-column from ch. 2) stay, documented as `const` data.

## Build and testing

20. MS-DOS makefiles, Borland/Microsoft toolchain switches → hosted ISO C with
    `-std=c23` (or `c17` fallback per Modern C annex), warnings as errors.
21. "Run the whole compiler to test anything" → each phase unit-testable: feed a token
    array to the parser, compare emitted IR strings; golden files for codegen.
