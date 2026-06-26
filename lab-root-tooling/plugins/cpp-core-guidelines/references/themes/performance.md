---
title: "Theme: Performance"
slug: "performance"
kind: "theme"
source_html: "${HOME}/Downloads/C++ Core Guidelines.html"
build_script: "${LAB_ROOT}/plugins/cpp-core-guidelines/scripts/build_library.py"
---

# Theme: Performance

Guidance for cost-aware design, avoiding accidental overhead, and reasoning about performance-sensitive choices.

## Keywords

- `performance`
- `cost`
- `efficiency`
- `overhead`
- `measurement`

## Section Coverage

- [Per: Performance](../sections/per-performance.md): ??? should this section be in the main guide???
- [SL: The Standard Library](../sections/sl-the-standard-library.md): Using only the bare language, every task is tedious (in any language). Using a suitable library any task can be reasonably simple.
- [R: Resource management](../sections/r-resource-management.md): This section contains rules related to resources. A resource is anything that must be acquired and (explicitly or implicitly) released, such as memory, file handles, sockets,...
- [C: Classes and class hierarchies](../sections/c-classes-and-class-hierarchies.md): A class is a user-defined type, for which a programmer can define the representation, operations, and interfaces. Class hierarchies are used to organize related classes into...
- [T: Templates and generic programming](../sections/t-templates-and-generic-programming.md): Generic programming is programming using types and algorithms parameterized by types, values, and algorithms. In C++, generic programming is supported by the template language...
