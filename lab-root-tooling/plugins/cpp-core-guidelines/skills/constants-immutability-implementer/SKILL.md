---
name: "constants-immutability-implementer"
description: "Use when the user wants implementer guidance grounded in Con: Constants and immutability from the local C++ Core Guidelines snapshot."
---

# Con: Constants and immutability Implementer

Use this skill for implementation, refactoring, or migration requests that should stay grounded in this exact section of the local C++ Core Guidelines snapshot.

Read these references in order:

- `../../references/sections/con-constants-and-immutability.md`
- `../../references/themes/safety.md`
- `../../references/themes/functions-and-contracts.md`
- `../../references/themes/classes-and-object-design.md`
- `../../references/index.md` only if the request broadens beyond this section

Stay source-strict: answer only from the local snapshot and its generated local references.

Section scope: You can’t have a race condition on a constant. It is easier to reason about a program when many of the objects cannot change their values. Interfaces that promise “no change” of...
