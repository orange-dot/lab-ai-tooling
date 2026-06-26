# Banned And Preferred Terms

Use this as a rewrite pass for career materials. Some terms can remain in job titles, company names, quoted job descriptions, code symbols, URLs, existing file paths, or internal notes when changing them would break meaning.

## Hard Bans Or Near-Bans

Avoid these in visible career copy unless the source fact or prompt requires them:

- this demonstrates
- this proves
- evidence
- artifact
- claim
- implementation evidence
- not X, but Y
- not just
- more than just
- it is not about
- I am passionate about
- I would love the opportunity
- leverage
- utilize
- robust
- seamless
- cutting-edge
- deeply
- uniquely positioned
- holistic
- transformative
- game-changing
- fast-paced environment, unless quoted from the job description
- AI-native, unless the job description uses it or the material is explicitly for an AI-role target

## Preferred Verbs

Use direct work verbs:

- built
- shipped
- led
- worked on
- designed
- kept
- made
- reviewed
- stabilized
- migrated
- simplified
- debugged
- owned
- supported

## Preferred Scope Language

Use scope words when they protect truth:

- current scope
- local lab
- prototype
- production work
- review path
- shipping loop
- accepted upstream
- ready for user review
- not submitted
- draft

## Preferred AI Tooling Sentence

Use this shape when the user needs a clean AI-coding-tools boundary:

> I use AI coding tools daily, but keep architecture, review, and acceptance criteria in human hands.

Adjust details to the surface:

- CV: "Daily AI coding-tool use with human-owned architecture, review, and acceptance criteria."
- Cover letter: "I use AI coding tools every day, but I keep the architectural decisions and acceptance bar with the team."
- Form answer: "I use AI tools heavily for implementation speed, then rely on tests, review, and explicit acceptance criteria before treating work as done."

## Replacement Patterns

- "This demonstrates..." -> name what happened.
- "Evidence of..." -> name the result, metric, shipped change, or current scope.
- "Not X, but Y..." -> state Y directly.
- "I am passionate about..." -> give the specific reason this role or problem fits.
- "Leverage/utilize..." -> use.
- "Robust/seamless..." -> name the reliability behavior, user flow, test, or failure mode.
- "Cutting-edge..." -> name the technology and why it mattered.
- "Uniquely positioned..." -> give the two or three facts that create the fit.

## Grep Pass

Use this grep when revising a folder of Markdown career materials:

```bash
rg -n "this demonstrates|this proves|implementation evidence|\\bevidence\\b|\\bartifact\\b|\\bartifacts\\b|\\bclaim\\b|not just|more than just|it is not about|I am passionate about|I would love the opportunity|\\bleverage\\b|\\butilize\\b|\\brobust\\b|\\bseamless\\b|cutting-edge|\\bdeeply\\b|uniquely positioned|\\bAI-native\\b" .
```

Treat quoted job-description text separately from the applicant's own copy.
