---
title: "Theme: Safety"
slug: "safety"
kind: "theme"
source_html: "${HOME}/Downloads/C++ Core Guidelines.html"
build_script: "${LAB_ROOT}/plugins/cpp-core-guidelines/scripts/build_library.py"
---

# Theme: Safety

Safety-oriented guidance that emphasizes type discipline, lifetime management, invariants, and avoiding undefined behavior.

## Keywords

- `safety`
- `type safety`
- `resource safety`
- `invariants`
- `undefined behavior`

## Section Coverage

- [Abstract](../sections/abstract.md): This document is a set of guidelines for using C++ well. The aim of this document is to help people to use modern C++ effectively. By “modern C++” we mean effective use of the...
- [In: Introduction](../sections/in-introduction.md): This is a set of core guidelines for modern C++ (currently C++20 and C++17) taking likely future enhancements and ISO Technical Specifications (TSs) into account. The aim is to...
- [I: Interfaces](../sections/i-interfaces.md): An interface is a contract between two parts of a program. Precisely stating what is expected of a supplier of a service and a user of that service is essential. Having good...
- [C: Classes and class hierarchies](../sections/c-classes-and-class-hierarchies.md): A class is a user-defined type, for which a programmer can define the representation, operations, and interfaces. Class hierarchies are used to organize related classes into...
- [R: Resource management](../sections/r-resource-management.md): This section contains rules related to resources. A resource is anything that must be acquired and (explicitly or implicitly) released, such as memory, file handles, sockets,...
- [ES: Expressions and statements](../sections/es-expressions-and-statements.md): Expressions and statements are the lowest and most direct way of expressing actions and computation. Declarations in local scopes are statements.
- [E: Error handling](../sections/e-error-handling.md): It is not possible to recover from all errors. If recovery from an error is not possible, it is important to quickly “get out” in a well-defined way. A strategy for error...
- [Con: Constants and immutability](../sections/con-constants-and-immutability.md): You can’t have a race condition on a constant. It is easier to reason about a program when many of the objects cannot change their values. Interfaces that promise “no change” of...
- [SL: The Standard Library](../sections/sl-the-standard-library.md): Using only the bare language, every task is tedious (in any language). Using a suitable library any task can be reasonably simple.
- [Pro: Profiles](../sections/pro-profiles.md): Ideally, we would follow all of the guidelines. That would give the cleanest, most regular, least error-prone, and often the fastest code. Unfortunately, that is usually...
- [GSL: Guidelines support library](../sections/gsl-guidelines-support-library.md): The GSL is a small library of facilities designed to support this set of guidelines. Without these facilities, the guidelines would have to be far more restrictive on language...
