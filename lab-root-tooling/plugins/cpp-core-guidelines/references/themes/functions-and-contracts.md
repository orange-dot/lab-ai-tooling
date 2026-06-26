---
title: "Theme: Functions and Contracts"
slug: "functions-and-contracts"
kind: "theme"
source_html: "${HOME}/Downloads/C++ Core Guidelines.html"
build_script: "${LAB_ROOT}/plugins/cpp-core-guidelines/scripts/build_library.py"
---

# Theme: Functions and Contracts

Guidance for designing callable boundaries, preconditions, postconditions, and function-level correctness.

## Keywords

- `functions`
- `contracts`
- `preconditions`
- `postconditions`
- `call boundaries`

## Section Coverage

- [In: Introduction](../sections/in-introduction.md): This is a set of core guidelines for modern C++ (currently C++20 and C++17) taking likely future enhancements and ISO Technical Specifications (TSs) into account. The aim is to...
- [I: Interfaces](../sections/i-interfaces.md): An interface is a contract between two parts of a program. Precisely stating what is expected of a supplier of a service and a user of that service is essential. Having good...
- [F: Functions](../sections/f-functions.md): A function specifies an action or a computation that takes the system from one consistent state to the next. It is the fundamental building block of programs.
- [E: Error handling](../sections/e-error-handling.md): It is not possible to recover from all errors. If recovery from an error is not possible, it is important to quickly “get out” in a well-defined way. A strategy for error...
- [Con: Constants and immutability](../sections/con-constants-and-immutability.md): You can’t have a race condition on a constant. It is easier to reason about a program when many of the objects cannot change their values. Interfaces that promise “no change” of...
