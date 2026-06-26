---
name: "source-navigation"
description: "Use when the user asks about the cloned AaronNGray/CompilerDesignInC source tree, source files that accompany Holub's book, build layout, Makefiles, or mapping book listings to local files."
---

# Source Navigation

Use this skill for questions about the companion source repository.

Read these references in order:

- `../../references/source-map.md`
- `../../references/index.md` if the request should route back to book chapters
- the concrete source files under `${LAB_ROOT}/workspace/research/CompilerDesignInC`

Important defaults:

- Treat `compiler/SRC/COMPILER/C` as the chapter 6 C compiler implementation.
- Treat `compiler/SRC/COMPILER/LEX` as the Lex implementation.
- Treat `compiler/SRC/COMPILER/PARSER` plus `compiler/LIB/LLAMA.PAR` and `compiler/LIB/OCCS.PAR` as the LLama/Occs implementation surface.
- Treat `compiler/WORK` as small examples and exercises.
- Expect legacy build assumptions and hardcoded historical paths; do not promise a clean modern build without a separate porting pass.
