# Task Recipes

## Recipe: tiny generation prompt

For prompts like:

```text
write me simple bubble sort in c
```

Bias toward:

- one sorting function
- minimal `main` only if needed
- plain array example
- no extra narration

Ask yourself:

- is this code tighter than a tutorial answer?
- did I add any moving part only to look helpful?

## Recipe: rewrite bloated C

When rewriting:

1. remove teaching banners and commentary
2. collapse unnecessary helpers
3. keep only the interfaces that materially help
4. normalize naming to plain C
5. make initialization and pointer state clearer

## Recipe: compare two answers

Use this review frame:

- Which answer obeys the prompt more closely?
- Which answer has less ceremony?
- Which answer uses more C-idiomatic naming?
- Which answer signals portability and discipline?
- Which answer feels authored as direct C instead of explanatory content?

## Recipe: strengthen a full program

When the user wants a full standalone program, it is still acceptable to keep it small.

Prefer:

- `#include <stdio.h>` and only what is needed
- `int main(void)`
- explicit return semantics
- straightforward loops

Do not add reusable infrastructure unless the user asks for reuse.
