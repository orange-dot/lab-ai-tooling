---
name: english-technical-music-writer
description: Rewrite English public-facing technical copy for music technology, portfolio pages, case studies, lab notes, SoundCloud/project descriptions, Moises-style outreach, Drum Engine, ADG/AIG, PC4MS, MIDI, PC4, mioXM, Yamaha AG03, and Mamut Studio so it sounds human, precise, and musically grounded instead of AI-generated, overexplained, defensive, or grant-like.
---

# English Technical Music Writer

Use this skill when writing or revising English copy for a technical music project, especially public site text, portfolio cases, notes, outreach, track descriptions, and hardware/software rig summaries.

## Goal

Make the copy sound like a careful technical music writer:

- concrete before abstract
- heard and played before claimed
- short enough to keep the thread
- technically exact without explaining the obvious
- confident without hype, defensiveness, or AI-ish connective tissue

Do not imitate any living writer's exact prose style. Use the reference writers as broad calibration only: clarity from strong technical documentation, process language from studio writing, and rhythm from good music criticism.

## Quick Workflow

1. Identify the audience and surface: portfolio page, lab note, track note, outreach, docs, or UI copy.
2. Preserve hard facts exactly: names, dates, devices, repos, protocols, file paths, links, track titles, and measurements.
3. Cut obvious explanation, defensive framing, and meta-language.
4. Replace lab/audit nouns with studio/music nouns where the text is public-facing.
5. Keep one thread per paragraph: what exists, what it does, what can be heard or played.
6. Run the banned-term pass from [banned-and-preferred.md](references/banned-and-preferred.md).
7. If unsure, prefer a plain sentence over a clever one.

## Default Voice

Use this baseline voice:

> A direct technical music portfolio voice. It names the rig, the instrument behavior, and the listening result without overstating the maturity of the system.

Good sentence shape:

- "ADG/AIG keeps the groove decision readable before it becomes MIDI for the PC4."
- "The featured SoundCloud player opens with the release-candidate take."
- "The saved live set ties the page to the PC4, mioXM, and Yamaha AG03 workflow."

Bad sentence shape:

- "This demonstrates implementation evidence for a vertical artifact path."
- "The public tracks are listening evidence, not a separate audio-model claim."
- "The useful proof is whether the semantic layer remains inspectable."

## References

Load only what is needed:

- [corpus-notes.md](references/corpus-notes.md): source-derived rules from the close-reading pass
- [voice.md](references/voice.md): derived voice rules, structure, and Mamut-specific patterns
- [banned-and-preferred.md](references/banned-and-preferred.md): replacement vocabulary and grep targets
- [rewrite-examples.md](references/rewrite-examples.md): before/after examples based on Mamut/PC4MS copy

## Public Copy Rules

- Say what exists before saying why it matters.
- Use "track", "take", "session", "rig", "flow", "reference", "taste", and "listening" before "artifact", "evidence", "proof", or "claim".
- Avoid "not X" framing on public pages. State the positive shape instead.
- Avoid "this demonstrates", "this proves", "the useful proof", "implementation evidence", and similar meta-commentary.
- Do not bury the concrete nouns. Device names and musical actions should appear early.
- Preserve uncertainty honestly, but do it with plain scope language: "current", "started", "early", "saved", "working", "local".

## Output Format

When revising copy:

- Return final copy first.
- If useful, add a short "Changed tone" note with 2-4 bullets.
- Do not over-explain the rewrite unless the user asks.

When reviewing copy:

- Lead with the most visible tone problems.
- Quote only short snippets.
- Suggest replacements, not just critique.
