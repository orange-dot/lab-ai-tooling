---
title: "Theme: Classes and Object Design"
slug: "classes-and-object-design"
kind: "theme"
source_html: "${HOME}/Downloads/C++ Core Guidelines.html"
build_script: "${LAB_ROOT}/plugins/cpp-core-guidelines/scripts/build_library.py"
---

# Theme: Classes and Object Design

Guidance for type design, class hierarchies, object semantics, and well-formed abstraction boundaries.

## Keywords

- `classes`
- `objects`
- `hierarchies`
- `value semantics`
- `type design`

## Section Coverage

- [C: Classes and class hierarchies](../sections/c-classes-and-class-hierarchies.md): A class is a user-defined type, for which a programmer can define the representation, operations, and interfaces. Class hierarchies are used to organize related classes into...
- [Enum: Enumerations](../sections/enum-enumerations.md): Enumerations are used to define sets of integer values and for defining types for such sets of values. There are two kinds of enumerations, “plain” enum s and class enum s.
- [R: Resource management](../sections/r-resource-management.md): This section contains rules related to resources. A resource is anything that must be acquired and (explicitly or implicitly) released, such as memory, file handles, sockets,...
- [Con: Constants and immutability](../sections/con-constants-and-immutability.md): You can’t have a race condition on a constant. It is easier to reason about a program when many of the objects cannot change their values. Interfaces that promise “no change” of...
- [SF: Source files](../sections/sf-source-files.md): Distinguish between declarations (used as interfaces) and definitions (used as implementations). Use header files to represent interfaces and to emphasize logical structure.
