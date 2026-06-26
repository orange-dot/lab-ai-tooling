---
title: "Theme: Error Handling"
slug: "error-handling"
kind: "theme"
source_html: "${HOME}/Downloads/C++ Core Guidelines.html"
build_script: "${LAB_ROOT}/plugins/cpp-core-guidelines/scripts/build_library.py"
---

# Theme: Error Handling

Guidance for expressing failure, exception safety, recovery strategy, and consistent error paths.

## Keywords

- `errors`
- `exceptions`
- `failure`
- `recovery`
- `error handling`

## Section Coverage

- [E: Error handling](../sections/e-error-handling.md): It is not possible to recover from all errors. If recovery from an error is not possible, it is important to quickly “get out” in a well-defined way. A strategy for error...
- [I: Interfaces](../sections/i-interfaces.md): An interface is a contract between two parts of a program. Precisely stating what is expected of a supplier of a service and a user of that service is essential. Having good...
- [F: Functions](../sections/f-functions.md): A function specifies an action or a computation that takes the system from one consistent state to the next. It is the fundamental building block of programs.
- [C: Classes and class hierarchies](../sections/c-classes-and-class-hierarchies.md): A class is a user-defined type, for which a programmer can define the representation, operations, and interfaces. Class hierarchies are used to organize related classes into...
- [NR: Non-Rules and myths](../sections/nr-non-rules-and-myths.md): This section contains rules and guidelines that are popular somewhere, but that we deliberately don’t recommend. We know perfectly well that there have been times and places...
