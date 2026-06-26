---
title: "Theme: Concurrency"
slug: "concurrency"
kind: "theme"
source_html: "${HOME}/Downloads/C++ Core Guidelines.html"
build_script: "${LAB_ROOT}/plugins/cpp-core-guidelines/scripts/build_library.py"
---

# Theme: Concurrency

Guidance for concurrent code, synchronization, ownership boundaries, and safe parallel execution.

## Keywords

- `concurrency`
- `parallelism`
- `threads`
- `synchronization`
- `shared state`

## Section Coverage

- [CP: Concurrency and parallelism](../sections/cp-concurrency-and-parallelism.md): We often want our computers to do many tasks at the same time (or at least appear to do them at the same time). The reasons for doing so vary (e.g., waiting for many events...
- [R: Resource management](../sections/r-resource-management.md): This section contains rules related to resources. A resource is anything that must be acquired and (explicitly or implicitly) released, such as memory, file handles, sockets,...
- [E: Error handling](../sections/e-error-handling.md): It is not possible to recover from all errors. If recovery from an error is not possible, it is important to quickly “get out” in a well-defined way. A strategy for error...
- [SL: The Standard Library](../sections/sl-the-standard-library.md): Using only the bare language, every task is tedious (in any language). Using a suitable library any task can be reasonably simple.
- [Pro: Profiles](../sections/pro-profiles.md): Ideally, we would follow all of the guidelines. That would give the cleanest, most regular, least error-prone, and often the fastest code. Unfortunately, that is usually...
