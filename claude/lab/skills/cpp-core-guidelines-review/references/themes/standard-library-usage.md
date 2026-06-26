---
title: "Theme: Standard Library Usage"
slug: "standard-library-usage"
kind: "theme"
source_html: "${HOME}/Downloads/C++ Core Guidelines.html"
build_script: "${LAB_ROOT}/plugins/cpp-core-guidelines/scripts/build_library.py"
---

# Theme: Standard Library Usage

Guidance for leaning on the standard library and guideline support types instead of rebuilding low-level machinery.

## Keywords

- `standard library`
- `gsl`
- `containers`
- `algorithms`
- `library`

## Section Coverage

- [SL: The Standard Library](../sections/sl-the-standard-library.md): Using only the bare language, every task is tedious (in any language). Using a suitable library any task can be reasonably simple.
- [GSL: Guidelines support library](../sections/gsl-guidelines-support-library.md): The GSL is a small library of facilities designed to support this set of guidelines. Without these facilities, the guidelines would have to be far more restrictive on language...
- [R: Resource management](../sections/r-resource-management.md): This section contains rules related to resources. A resource is anything that must be acquired and (explicitly or implicitly) released, such as memory, file handles, sockets,...
- [I: Interfaces](../sections/i-interfaces.md): An interface is a contract between two parts of a program. Precisely stating what is expected of a supplier of a service and a user of that service is essential. Having good...
- [Appendix A: Libraries](../sections/appendix-a-libraries.md): This section lists recommended libraries, and explicitly recommends a few.
