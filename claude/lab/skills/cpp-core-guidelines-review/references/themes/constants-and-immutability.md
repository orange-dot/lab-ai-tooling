---
title: "Theme: Constants and Immutability"
slug: "constants-and-immutability"
kind: "theme"
source_html: "${HOME}/Downloads/C++ Core Guidelines.html"
build_script: "${LAB_ROOT}/plugins/cpp-core-guidelines/scripts/build_library.py"
---

# Theme: Constants and Immutability

Guidance for const-correctness, stable state, and reducing mutation surfaces.

## Keywords

- `const`
- `immutability`
- `state`
- `mutation`
- `readonly`

## Section Coverage

- [Con: Constants and immutability](../sections/con-constants-and-immutability.md): You can’t have a race condition on a constant. It is easier to reason about a program when many of the objects cannot change their values. Interfaces that promise “no change” of...
- [I: Interfaces](../sections/i-interfaces.md): An interface is a contract between two parts of a program. Precisely stating what is expected of a supplier of a service and a user of that service is essential. Having good...
- [C: Classes and class hierarchies](../sections/c-classes-and-class-hierarchies.md): A class is a user-defined type, for which a programmer can define the representation, operations, and interfaces. Class hierarchies are used to organize related classes into...
- [F: Functions](../sections/f-functions.md): A function specifies an action or a computation that takes the system from one consistent state to the next. It is the fundamental building block of programs.
- [ES: Expressions and statements](../sections/es-expressions-and-statements.md): Expressions and statements are the lowest and most direct way of expressing actions and computation. Declarations in local scopes are statements.
