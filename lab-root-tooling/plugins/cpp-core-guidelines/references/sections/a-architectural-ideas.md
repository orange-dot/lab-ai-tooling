---
title: "A: Architectural ideas"
slug: "a-architectural-ideas"
kind: "support"
section_code: "A"
source_html: "${HOME}/Downloads/C++ Core Guidelines.html"
source_anchor: "a-architectural-ideas"
build_script: "${LAB_ROOT}/plugins/cpp-core-guidelines/scripts/build_library.py"
---

# A: Architectural ideas

Source anchor: `a-architectural-ideas`

Summary: This section contains ideas about higher-level architectural ideas and libraries.

Captured rule-like headings: 3

## Extract

This section contains ideas about higher-level architectural ideas and libraries.

Architectural rule summary:

- [A.1: Separate stable code from less stable code](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#ra-stable)
- [A.2: Express potentially reusable parts as a library](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#ra-lib)
- [A.4: There should be no cycles among libraries](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#ra-dag)
- [???](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#???)
- [???](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#???)
- [???](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#???)
- [???](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#???)
- [???](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#???)
- [???](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en#???)

### A.1: Separate stable code from less stable code

Isolating less stable code facilitates its unit testing, interface improvement, refactoring, and eventual deprecation.

### A.2: Express potentially reusable parts as a library

##### Reason

##### Note

A library is a collection of declarations and definitions maintained, documented, and shipped together. A library could be a set of headers (a “header-only library”) or a set of headers plus a set of object files. You can statically or dynamically link a library into a program, or you can `#include` a header-only library.

### A.4: There should be no cycles among libraries

##### Reason

- A cycle complicates the build process.
- Cycles are hard to understand and might introduce indeterminism (unspecified behavior).

##### Note

A library can contain cyclic references in the definition of its components. For example:

```
???
```

However, a library should not depend on another that depends on it.
