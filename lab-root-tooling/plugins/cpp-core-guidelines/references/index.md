---
title: "C++ Core Guidelines Index"
slug: "library-index"
kind: "index"
source_html: "${HOME}/Downloads/C++ Core Guidelines.html"
source_html_sha256: "6f54d391ea0d82e1aa2be824f29b3736daddfc4aca709873e8bb6086a70cda64"
source_assets_dir: "${HOME}/Downloads/C++ Core Guidelines_files"
build_script: "${LAB_ROOT}/plugins/cpp-core-guidelines/scripts/build_library.py"
---

# C++ Core Guidelines Index

Source HTML: `${HOME}/Downloads/C++ Core Guidelines.html`

Source SHA256: `6f54d391ea0d82e1aa2be824f29b3736daddfc4aca709873e8bb6086a70cda64`

Saved-from URL: `https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en`

Companion assets: `${HOME}/Downloads/C++ Core Guidelines_files`

Visible document date: `Jul 8, 2025`

## Full Extract

- [C++ Core Guidelines (Full Extract)](full-guidelines.md)
- [Rule Index](rules-index.md)

## Front Matter and Overview

- [Front Matter](sections/front-matter.md): This is a living document under continuous improvement. Had it been an open-source (code) project, this would have been release 0.8. Copying, use, modification, and creation of...
- [Abstract](sections/abstract.md): This document is a set of guidelines for using C++ well. The aim of this document is to help people to use modern C++ effectively. By “modern C++” we mean effective use of the...

## Core Sections

- [In: Introduction](sections/in-introduction.md): This is a set of core guidelines for modern C++ (currently C++20 and C++17) taking likely future enhancements and ISO Technical Specifications (TSs) into account. The aim is to...
- [P: Philosophy](sections/p-philosophy.md): The rules in this section are very general.
- [I: Interfaces](sections/i-interfaces.md): An interface is a contract between two parts of a program. Precisely stating what is expected of a supplier of a service and a user of that service is essential. Having good...
- [F: Functions](sections/f-functions.md): A function specifies an action or a computation that takes the system from one consistent state to the next. It is the fundamental building block of programs.
- [C: Classes and class hierarchies](sections/c-classes-and-class-hierarchies.md): A class is a user-defined type, for which a programmer can define the representation, operations, and interfaces. Class hierarchies are used to organize related classes into...
- [Enum: Enumerations](sections/enum-enumerations.md): Enumerations are used to define sets of integer values and for defining types for such sets of values. There are two kinds of enumerations, “plain” enum s and class enum s.
- [R: Resource management](sections/r-resource-management.md): This section contains rules related to resources. A resource is anything that must be acquired and (explicitly or implicitly) released, such as memory, file handles, sockets,...
- [ES: Expressions and statements](sections/es-expressions-and-statements.md): Expressions and statements are the lowest and most direct way of expressing actions and computation. Declarations in local scopes are statements.
- [Per: Performance](sections/per-performance.md): ??? should this section be in the main guide???
- [CP: Concurrency and parallelism](sections/cp-concurrency-and-parallelism.md): We often want our computers to do many tasks at the same time (or at least appear to do them at the same time). The reasons for doing so vary (e.g., waiting for many events...
- [E: Error handling](sections/e-error-handling.md): It is not possible to recover from all errors. If recovery from an error is not possible, it is important to quickly “get out” in a well-defined way. A strategy for error...
- [Con: Constants and immutability](sections/con-constants-and-immutability.md): You can’t have a race condition on a constant. It is easier to reason about a program when many of the objects cannot change their values. Interfaces that promise “no change” of...
- [T: Templates and generic programming](sections/t-templates-and-generic-programming.md): Generic programming is programming using types and algorithms parameterized by types, values, and algorithms. In C++, generic programming is supported by the template language...
- [CPL: C-style programming](sections/cpl-c-style-programming.md): C and C++ are closely related languages. They both originate in “Classic C” from 1978 and have evolved in ISO committees since then. Many attempts have been made to keep them...
- [SF: Source files](sections/sf-source-files.md): Distinguish between declarations (used as interfaces) and definitions (used as implementations). Use header files to represent interfaces and to emphasize logical structure.
- [SL: The Standard Library](sections/sl-the-standard-library.md): Using only the bare language, every task is tedious (in any language). Using a suitable library any task can be reasonably simple.

## Supporting Sections

- [A: Architectural ideas](sections/a-architectural-ideas.md): This section contains ideas about higher-level architectural ideas and libraries.
- [NR: Non-Rules and myths](sections/nr-non-rules-and-myths.md): This section contains rules and guidelines that are popular somewhere, but that we deliberately don’t recommend. We know perfectly well that there have been times and places...
- [RF: References](sections/rf-references.md): Many coding standards, rules, and guidelines have been written for C++, and especially for specialized uses of C++. Many
- [Pro: Profiles](sections/pro-profiles.md): Ideally, we would follow all of the guidelines. That would give the cleanest, most regular, least error-prone, and often the fastest code. Unfortunately, that is usually...
- [GSL: Guidelines support library](sections/gsl-guidelines-support-library.md): The GSL is a small library of facilities designed to support this set of guidelines. Without these facilities, the guidelines would have to be far more restrictive on language...
- [NL: Naming and layout suggestions](sections/nl-naming-and-layout-suggestions.md): Consistent naming and layout are helpful. If for no other reason because it minimizes “my style is better than your style” arguments. However, there are many, many, different...
- [FAQ: Answers to frequently asked questions](sections/faq-answers-to-frequently-asked-questions.md): This section covers answers to frequently asked questions about these guidelines.

## Appendices and Back Matter

- [Appendix A: Libraries](sections/appendix-a-libraries.md): This section lists recommended libraries, and explicitly recommends a few.
- [Appendix B: Modernizing code](sections/appendix-b-modernizing-code.md): Ideally, we follow all rules in all code. Realistically, we have to deal with a lot of old code:
- [Appendix C: Discussion](sections/appendix-c-discussion.md): This section contains follow-up material on rules and sets of rules. In particular, here we present further rationale, longer examples, and discussions of alternatives.
- [Appendix D: Supporting tools](sections/appendix-d-supporting-tools.md): This section contains a list of tools that directly support adoption of the C++ Core Guidelines. This list is not intended to be an exhaustive list of tools that are helpful in...
- [Glossary](sections/glossary.md): A relatively informal definition of terms used in the guidelines (based off the glossary in Programming: Principles and Practice using C++ )
- [To-do: Unclassified proto-rules](sections/todo-unclassified-proto-rules.md): This is our to-do list. Eventually, the entries will become rules or parts of rules. Alternatively, we will decide that no change is needed and delete the entry.
- [Bibliography](sections/bibliography.md): 

## Theme References

- [Safety](themes/safety.md)
- [Interfaces and APIs](themes/interfaces-and-apis.md)
- [Functions and Contracts](themes/functions-and-contracts.md)
- [Classes and Object Design](themes/classes-and-object-design.md)
- [Ownership and Resource Lifetime](themes/ownership-and-resource-lifetime.md)
- [Expressions, Statements, and Correctness](themes/expressions-statements-and-correctness.md)
- [Performance](themes/performance.md)
- [Concurrency](themes/concurrency.md)
- [Error Handling](themes/error-handling.md)
- [Constants and Immutability](themes/constants-and-immutability.md)
- [Templates and Generic Programming](themes/templates-and-generic-programming.md)
- [C-Style Legacy Constraints](themes/c-style-legacy-constraints.md)
- [Source Layout and Organization](themes/source-layout-and-organization.md)
- [Standard Library Usage](themes/standard-library-usage.md)
- [Modernization and Profiles](themes/modernization-and-profiles.md)

## Skill Roots

- `../skills/reference-navigation`
- `../skills/section-lookup`
- `../skills/rule-lookup`
- `../skills/support-sections-navigation`
- `../skills/*-reviewer` and `../skills/*-implementer`
