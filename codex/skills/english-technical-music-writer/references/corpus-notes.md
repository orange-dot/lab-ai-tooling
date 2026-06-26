# Corpus Notes

These notes are derived from a close reading pass. Use them as rules, not as style imitation. Do not copy source prose into user-facing drafts.

## Technical Writing

### Julia Evans: Good Questions

Source: https://jvns.ca/blog/good-questions/

Use:

- State the current understanding before asking or explaining.
- Prefer factual, answerable questions over vague topic clouds.
- Define terms and relationships early.
- Let basic questions reveal hidden assumptions.

For Mamut copy:

- Start from what the rig does now, then name the open question.
- Turn abstract claims into concrete relationships: ADG/AIG -> MIDI -> PC4 -> AG03.
- If a term is internal, give the shortest useful definition once.

Avoid:

- Writing as if the reader must already know the whole project.
- Hiding uncertainty behind confident abstraction.

### Julia Evans: Helpful Answers

Source: https://jvns.ca/blog/answer-questions-well/

Use:

- Clarify the actual question before answering.
- Match the answer to what the reader likely knows.
- Point to exact docs or exact paths when details matter.
- Explain the method only when the method helps the reader act.

For Mamut copy:

- A Moises reader probably cares about musician workflow before repo structure.
- A developer reader may need the build path and traces; a public portfolio visitor usually needs the sound, rig, and current loop.

Avoid:

- Recapping fundamentals the reader already understands.
- Saying "it is done" without the relevant path from input to result.

### Tom Johnson: API Documentation Crash Course

Source: https://idratherbewriting.com/slides/crash_course.html

Use:

- Keep reference and concept content distinct.
- Present technical material as interaction: input, method, output, response.
- Show an example when terminology varies.
- Treat a portfolio as an interface: what can the reader do next?

For Mamut copy:

- For ADG/AIG, show the lowering path rather than defining every field.
- For rig sections, use input/output shape: live controls in, PC4 performance out.

Avoid:

- Mixing conceptual positioning, endpoint-like detail, and personal narrative in one paragraph.

### Tom Johnson: Brevity

Source: https://idratherbewriting.com/2007/03/20/florida-competition-winner-explains-principle-of-successful-manual-brevity/

Use:

- Shorter text usually takes more thought.
- Chunk long explanations with subheads.
- Cut material that only proves the writer understands the topic.

For Mamut copy:

- A strong paragraph can be two sentences if the nouns are concrete.
- A heading should carry real information, not a thesis.

Avoid:

- Long explanatory ramps before the real object appears.

### Mark Baker: Every Page Is Page One

Source: https://mbakeranalecta.github.io/spfe-open-toolkit/spfe-docs-essays/every-page-is-page-one.html

Use:

- Every page should work as an entry point.
- Each topic needs a specific, limited purpose.
- Establish local context without retelling the whole project.
- Keep a consistent pattern across related notes.

For Mamut copy:

- A Drum Engine note should stand alone: what it covers, what rig it belongs to, why it matters.
- Related notes should share a pattern: object, flow, listening or build context, next link.

Avoid:

- Assuming a reader arrived through the homepage.
- Turning one note into a full project history.

### GitHub Docs Style Guide

Source: https://docs.github.com/en/contributing/style-guide-and-content-model/style-guide

Use:

- Prefer consistent product terms.
- Use exact names for technical objects.
- Keep examples stable and scoped.
- Avoid ambiguous shorthand when a term has product meaning.

For Mamut copy:

- Keep PC4, mioXM, Yamaha AG03, ADG/AIG, MIDI, and SoundCloud names exact.
- Use "PC4" after first mention of "Kurzweil PC4" on the same page.

Avoid:

- Varying names for the same thing just for prose color.
- Mixing UI labels, product names, and casual nicknames.

## Music And Studio Writing

### Brian Eno: Music Technology Interview

Source: https://www.muzines.co.uk/articles/eno-sense/2245

Use:

- Treat art as something that does work, not just something that symbolizes.
- Describe studio practice as a live circuit between player, process, and sound.
- Let systems, limits, and repetition explain musical character.

For Mamut copy:

- Drum Engine language should say what the drummer system does in the loop.
- "Responsive drummer" is stronger when tied to listening and correction.

Avoid:

- Explaining a system as if it exists only to prove a concept.

### Brian Eno: Ambient Process

Source: https://www.musicradar.com/news/classic-brian-eno-interview-reveals-how-he-really-produces-ambient-music

Use:

- Process can be concrete and modest: one note, timing, repetition, patience.
- Specific numbers or timings can make a process feel real.
- Delayed payoff can be part of the musical workflow.

For Mamut copy:

- The saved live set matters because it has concrete settings and a repeatable rig.
- Use the 143 BPM / four-bar chunk detail when it anchors the copy.

Avoid:

- Turning process into mystical language.

### Brian Eno: DX7 And Economy

Source: https://www.musicradar.com/news/brian-eno-interview

Use:

- Rapport with a tool can matter more than option count.
- Character often comes from controlled instability.
- Economy can make a larger musical result than feature breadth.

For Mamut copy:

- Emphasize the PC4, mioXM, and AG03 as a learned rig, not just a list of devices.
- Present the Drum Engine as a narrow working loop before describing future breadth.

Avoid:

- Feature lists that make the project feel wider than it is.

### Simon Reynolds: Rave Confessions

Source: https://www.electronicbeats.net/simon-reynolds/

Use:

- Music writing can read behavior, context, and technology together.
- A genre or tool matters when it changes motion, social behavior, or listening habits.
- Curiosity can stay open without pretending everything is equally good.

For Mamut copy:

- Tie drums to what happens in the track: lock, motion, fill pressure, surface, response.
- Keep cultural framing small unless the section is explicitly about audience or genre.

Avoid:

- Criticism that becomes only intellectual and stops hearing the track.

### Kelefa Sanneh: Major Labels Interview

Source: https://pitchfork.com/thepitch/kelefa-sanneh-interview-rockism-major-labels-book/

Use:

- Explain genre and taste as things listeners and musicians use, not just categories.
- Respect unfashionable or mixed forms when they have a real audience or use.
- Let context complicate the claim instead of making the prose defensive.

For Mamut copy:

- "Manual taste" and "player control" should stay grounded in what the musician accepts, rejects, or revises.
- Avoid apologizing for hybrid work; describe the working mix plainly.

Avoid:

- Writing as if technical legitimacy has to be defended before music can appear.

### Sasha Frere-Jones: New Yorker Music Pieces

Sources:

- https://www.newyorker.com/contributors/sasha-frere-jones
- https://www.newyorker.com/culture/culture-desk/the-beautiful-unpredictable-life-of-ryuichi-sakamoto

Use:

- Put sonic detail next to human or technical context.
- A strong image can carry a paragraph if it is anchored in sound.
- Treat technology as part of musical life, not a separate explainer box.

For Mamut copy:

- Use a concrete sonic or performance detail when a section gets abstract.
- Let "PC4 plays", "AG03 monitors", and "SoundCloud take" do work before adding interpretation.

Avoid:

- Decorative metaphor that hides the rig.
