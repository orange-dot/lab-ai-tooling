---
name: "error-handling-implementer"
description: "Use when the user wants implementer guidance grounded in E: Error handling from the local C++ Core Guidelines snapshot."
---

# E: Error handling Implementer

Use this skill for implementation, refactoring, or migration requests that should stay grounded in this exact section of the local C++ Core Guidelines snapshot.

Read these references in order:

- `../../references/sections/e-error-handling.md`
- `../../references/themes/safety.md`
- `../../references/themes/interfaces-and-apis.md`
- `../../references/themes/functions-and-contracts.md`
- `../../references/index.md` only if the request broadens beyond this section

Stay source-strict: answer only from the local snapshot and its generated local references.

Section scope: It is not possible to recover from all errors. If recovery from an error is not possible, it is important to quickly “get out” in a well-defined way. A strategy for error...
