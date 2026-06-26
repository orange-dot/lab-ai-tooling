---
title: "Theme: Source Layout and Organization"
slug: "source-layout-and-organization"
kind: "theme"
source_html: "${HOME}/Downloads/C++ Core Guidelines.html"
build_script: "${LAB_ROOT}/plugins/cpp-core-guidelines/scripts/build_library.py"
---

# Theme: Source Layout and Organization

Guidance for translation-unit boundaries, naming, layout, profiles, and tooling-aware organization.

## Keywords

- `source files`
- `layout`
- `organization`
- `naming`
- `tooling`

## Section Coverage

- [SF: Source files](../sections/sf-source-files.md): Distinguish between declarations (used as interfaces) and definitions (used as implementations). Use header files to represent interfaces and to emphasize logical structure.
- [NL: Naming and layout suggestions](../sections/nl-naming-and-layout-suggestions.md): Consistent naming and layout are helpful. If for no other reason because it minimizes “my style is better than your style” arguments. However, there are many, many, different...
- [Pro: Profiles](../sections/pro-profiles.md): Ideally, we would follow all of the guidelines. That would give the cleanest, most regular, least error-prone, and often the fastest code. Unfortunately, that is usually...
- [Appendix D: Supporting tools](../sections/appendix-d-supporting-tools.md): This section contains a list of tools that directly support adoption of the C++ Core Guidelines. This list is not intended to be an exhaustive list of tools that are helpful in...
