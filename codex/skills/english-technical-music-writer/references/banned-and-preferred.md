# Banned And Preferred Terms

Use this as a rewrite pass for public copy. Some banned terms can remain in code symbols, URLs, existing file paths, or internal docs when changing them would break links.

## Hard Bans For Public Portfolio Copy

- artifact
- evidence
- proof
- claim
- authority
- demonstrates
- implementation evidence
- listening artifact
- primary listening artifact
- public listening evidence
- separate audio-model claim
- not a generator
- not a drum generator
- not marketing
- non-goal
- inspectable, unless the text is clearly for developers

## Preferred Replacements

- artifact -> take, track, file, session file, generated MIDI, trace file
- evidence -> reference, source note, session note, listening reference
- proof -> path, working loop, flow, result, listening pass
- claim -> description, scope, current shape
- authority -> taste, control, selected corpus, player choice
- demonstrates -> connects, shows, uses, routes, plays
- implementation trail -> build notes, build path, source notes
- source trail -> source home, source repo, project notes

## Grep Pass

Use this grep when revising a site:

```bash
rg -n "primary listening artifact|listening artifact|implementation evidence|operator evidence|Proof angle|Vertical proof|What the flow proves|Hardware evidence|public listening artifacts|session artifacts|generated artifacts|Trace artifacts|\\bevidence\\b|\\bproof\\b|\\bartifact\\b|\\bartifacts\\b|\\bauthority\\b|\\bclaim\\b|not a|not .*claim|separate audio-model|implementation trail|source trail|\\binspect\\b" src public
```

Treat code-only hits separately from visible copy.
