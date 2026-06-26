---
title: "Theme: Expressions, Statements, and Correctness"
slug: "expressions-statements-and-correctness"
kind: "theme"
source_html: "${HOME}/Downloads/C++ Core Guidelines.html"
build_script: "${LAB_ROOT}/plugins/cpp-core-guidelines/scripts/build_library.py"
---

# Theme: Expressions, Statements, and Correctness

Guidance for clear expressions, predictable control flow, assertions, and avoiding subtle semantic traps.

## Keywords

- `expressions`
- `statements`
- `correctness`
- `control flow`
- `assertions`

## Section Coverage

- [ES: Expressions and statements](../sections/es-expressions-and-statements.md): Expressions and statements are the lowest and most direct way of expressing actions and computation. Declarations in local scopes are statements.
- [Con: Constants and immutability](../sections/con-constants-and-immutability.md): You can’t have a race condition on a constant. It is easier to reason about a program when many of the objects cannot change their values. Interfaces that promise “no change” of...
- [E: Error handling](../sections/e-error-handling.md): It is not possible to recover from all errors. If recovery from an error is not possible, it is important to quickly “get out” in a well-defined way. A strategy for error...
- [CPL: C-style programming](../sections/cpl-c-style-programming.md): C and C++ are closely related languages. They both originate in “Classic C” from 1978 and have evolved in ISO committees since then. Many attempts have been made to keep them...
- [NR: Non-Rules and myths](../sections/nr-non-rules-and-myths.md): This section contains rules and guidelines that are popular somewhere, but that we deliberately don’t recommend. We know perfectly well that there have been times and places...
