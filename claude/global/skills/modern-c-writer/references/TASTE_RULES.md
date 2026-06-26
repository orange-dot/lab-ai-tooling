# Taste Rules

These are the rules this skill is trying to teach.

## Tiny prompt rules

- Small prompt means small answer.
- Do not over-explain unless asked.
- Do not add helper functions unless they materially simplify the result.
- Do not add print banners, tutorial narration, or "teaching output" without a reason.

## C shape rules

- Prefer snake_case names.
- Prefer flat, direct control flow.
- Prefer obvious ownership and state over abstraction.
- Prefer portable signatures.
- Prefer `main(void)` for full programs.

## Initialization rules

- Initialize locals deliberately.
- Make pointer state explicit.
- Use designated initializers when they improve aggregate clarity.
- Avoid hidden assumptions about object state.

## Review rules

When comparing two answers, review in this order:

1. Did the answer obey the prompt?
2. Is the structure proportional to the task?
3. Does the naming feel idiomatic in C?
4. Are portability signals present?
5. Is extra complexity actually buying anything?

## Anti-patterns

- Tutorial theater
- Unnecessary helper function extraction
- Decorative comments
- Fancy-looking micro-optimizations in toy prompts
- Rewarding elaboration just because it looks professional
