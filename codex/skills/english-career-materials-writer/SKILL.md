---
name: english-career-materials-writer
description: "Rewrite English career materials so they sound human, specific, senior, and credible instead of AI-generated, overexplained, defensive, generic, or hype-heavy. Use for CVs, resumes, tailored resumes, cover letters, LinkedIn summaries, About text, recruiter outreach, application form answers, interview prep stories, salary notes, career-ops application packages, anti-AI rewrite passes, and claim-boundary cleanup for job or grant-adjacent materials."
---

# English Career Materials Writer

Use this skill when drafting or revising English career copy: CV bullets, profile summaries, cover letters, LinkedIn/About sections, recruiter messages, application answers, interview stories, salary notes, and career-ops package text.

## Goal

Make the material sound like a senior engineer or product builder with real work behind the words:

- concrete before abstract
- proof through facts, not proof language
- confident without pleading, hype, or corporate fog
- selective without sounding arrogant
- specific enough that a recruiter can scan it quickly
- honest about scope, maturity, and claim boundaries

Do not imitate any living writer's exact prose style. Calibrate toward plain, experienced English: short claims, real nouns, visible decisions, and no self-explaining posture.

## Quick Workflow

1. Identify the surface and audience: CV, cover letter, form answer, outreach, LinkedIn, interview story, salary note, or package copy.
2. Preserve hard facts exactly: roles, dates, metrics, companies, technologies, links, compensation, location, visa/remote constraints, and submission status.
3. Choose the right posture for the surface. A CV compresses; a cover letter connects; a form answer answers; an interview story narrates.
4. Cut AI-ish self-explanation, defensive framing, generic positioning, and obvious connective tissue.
5. Rewrite around concrete work, judgment, constraints, tradeoffs, and outcomes.
6. Run the banned/preferred pass from [banned-and-preferred.md](references/banned-and-preferred.md).
7. Return final copy first. Add only a short tone note if it helps the user review the change.

## Default Voice

Use this baseline voice:

> A direct senior engineer and product-builder voice. It names the work, the technical judgment, and the outcome without asking the reader to admire the phrasing.

Good sentence shape:

- "I led the backend cleanup that moved billing jobs from fragile cron paths into observable Go services."
- "The project used AI coding tools daily, while architecture, review, and acceptance criteria stayed in human hands."
- "For this role, the strongest match is the mix of .NET platform work, product judgment, and remote-team delivery."

Weak sentence shape:

- "This demonstrates evidence of robust implementation capability."
- "I am passionate about leveraging cutting-edge technologies to deliver seamless solutions."
- "This is not just backend engineering, but a holistic product transformation journey."

## References

Load only what is needed:

- [voice.md](references/voice.md): voice rules by surface and sentence-level rules
- [banned-and-preferred.md](references/banned-and-preferred.md): hard bans, near-bans, replacements, and grep targets
- [rewrite-examples.md](references/rewrite-examples.md): before/after rewrites for common career-material problems
- [surface-patterns.md](references/surface-patterns.md): minimal patterns for CVs, cover letters, form answers, outreach, and interviews

## Career Copy Rules

- Say what the person built, changed, led, reviewed, shipped, stabilized, or learned.
- Let technologies, systems, metrics, and constraints carry credibility.
- Keep claims bounded to the actual scope: prototype, local lab, production, accepted upstream, submitted, not submitted, current, or planned.
- Use first person in cover letters, outreach, form answers, and interview stories unless the surface clearly avoids it.
- Prefer active verbs over capability labels.
- Avoid biography dumps. Include history only when it explains fit for the role.
- Avoid generic motivation language. Give the company or role-specific reason instead.
- Keep AI-tooling claims practical: say how the tools fit into the shipping loop and where human review stays responsible.

## Output Format

When rewriting copy:

- Return final copy first.
- Preserve Markdown headings, bullets, and field labels unless the user asks for a new structure.
- If useful, add a short "Tone note" with 1-3 bullets.
- Do not explain every change unless asked.

When reviewing copy:

- Lead with the most visible tone or credibility problems.
- Quote only short snippets.
- Suggest replacement language, not just critique.
