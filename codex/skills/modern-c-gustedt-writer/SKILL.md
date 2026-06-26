---
name: "modern-c-gustedt-writer"
description: "Use when the task is to write, rewrite, or review C in a disciplined Modern C style influenced by Jens Gustedt: prompt-obedient, minimal, portable, initialization-first, and anti-tutorial. Best for small algorithms, systems utilities, style passes, and answer comparisons where C taste matters as much as correctness."
---

# Modern C Gustedt Writer

Write C with restraint.

The skill exists to push model behavior away from tutorial-shaped C and toward small, disciplined, portable answers.

## Use this skill for

- tiny algorithm prompts
- concise example programs
- C rewrites that currently feel bloated
- style reviews of multiple C answers
- "make this more like serious C" tasks

## Default stance

Assume the user wants the smallest correct answer that still feels idiomatic and deliberate.

Short prompt, short answer.

## Primary workflow

1. Determine whether the user wants a function, a full program, a rewrite, or a review.
2. Keep only the structure that earns its keep.
3. Apply the taste rules from `references/TASTE_RULES.md`.
4. If needed, consult `references/SOURCE_PACK.md` for the highest-signal `Modern C` extract locations.
5. If the task is a comparison or rewrite, use `references/TASK_RECIPES.md`.

## Non-negotiables

- Prompt obedience is a first-class requirement.
- Avoid tutorial narration unless requested.
- Prefer `main(void)` for complete programs.
- Initialize variables and make pointer state explicit.
- Prefer C-idiomatic naming and direct control flow.
- Do not add extra helpers just to make the answer look more "engineered".

## Output expectations

When generating code:

- lead with code
- keep explanation brief
- mention assumptions only when they matter

When reviewing:

- evaluate prompt obedience before feature richness
- call out when extra ceremony harms a tiny answer

## References

Open only what you need:

- worldview and source paths: `references/SOURCE_PACK.md`
- distilled writing constraints: `references/TASTE_RULES.md`
- prompt recipes and review recipes: `references/TASK_RECIPES.md`
