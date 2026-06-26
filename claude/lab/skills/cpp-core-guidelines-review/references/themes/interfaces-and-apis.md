---
title: "Theme: Interfaces and APIs"
slug: "interfaces-and-apis"
kind: "theme"
source_html: "${HOME}/Downloads/C++ Core Guidelines.html"
build_script: "${LAB_ROOT}/plugins/cpp-core-guidelines/scripts/build_library.py"
---

# Theme: Interfaces and APIs

Cross-cutting guidance for explicit contracts, stable interfaces, and precise API design.

## Keywords

- `interfaces`
- `apis`
- `contracts`
- `abstractions`
- `design`

## Section Coverage

- [In: Introduction](../sections/in-introduction.md): This is a set of core guidelines for modern C++ (currently C++20 and C++17) taking likely future enhancements and ISO Technical Specifications (TSs) into account. The aim is to...
- [I: Interfaces](../sections/i-interfaces.md): An interface is a contract between two parts of a program. Precisely stating what is expected of a supplier of a service and a user of that service is essential. Having good...
- [F: Functions](../sections/f-functions.md): A function specifies an action or a computation that takes the system from one consistent state to the next. It is the fundamental building block of programs.
- [C: Classes and class hierarchies](../sections/c-classes-and-class-hierarchies.md): A class is a user-defined type, for which a programmer can define the representation, operations, and interfaces. Class hierarchies are used to organize related classes into...
- [E: Error handling](../sections/e-error-handling.md): It is not possible to recover from all errors. If recovery from an error is not possible, it is important to quickly “get out” in a well-defined way. A strategy for error...
- [SL: The Standard Library](../sections/sl-the-standard-library.md): Using only the bare language, every task is tedious (in any language). Using a suitable library any task can be reasonably simple.
