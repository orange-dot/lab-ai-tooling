# Terminologija

Use this file as a biasing reference, not as a rigid dictionary.
Choose the Serbian equivalent only when it sounds established and natural in context.

## Prefer Serbian

| English term | Preferred Serbian | Notes |
| --- | --- | --- |
| binary | izvršna datoteka; izvršni program | Use `binarni` only when the meaning is adjectival. Avoid `binar` as a noun for an executable artifact. |
| desktop | radna površina | In prose, prefer `aplikacija za radnu površinu`, `program za radnu površinu`, `okruženje radne površine`. |
| workflow | tok rada | Also `radni tok` when the project already uses it consistently. |
| scope | opseg | Use `domet` only for meaning, not product scope. |
| export | izvoz | Verb: `izvesti`. |
| import | uvoz | Verb: `uvesti`. |
| input | ulaz | In UI: `ulazni`. |
| output | izlaz | In UI: `izlazni`. |
| feature | funkcija; mogućnost; svojstvo | Pick by context, not mechanically. |
| fallback | rezervni režim; rezervna grana; pričuvno rješenje | Use the shortest natural option for the context. |
| delta | promjena; odstupanje; razlika | Avoid keeping `delta` in ordinary prose unless mathematically intended. |
| selector | birač; izbor | UI context decides. |
| monitor/monitoring | praćenje; nadzor | Keep `monitor` only for the physical display. |
| export inspector | pregled izvoza | Prefer function over literal calque. |
| viewer | preglednik; prikaz | Prefer the one that matches existing product language. |
| timeline | vremenska linija | Established enough in software/UI prose. |

## Usually Keep English

Keep these in English unless the project already has a strong house style:

- `crate`
- `build`
- `deploy`
- `backend`
- `frontend`
- `fullstack`
- `plugin`
- `MIDI`
- `DAW`
- `Rust`
- protocol names, API names, route literals, CLI commands, model names, and repository identifiers

## Context-Sensitive Terms

| Term | Prefer | Keep / Alternate | Notes |
| --- | --- | --- | --- |
| routing | usmjeravanje | rutiranje | In audio/MIDI and networking prose, `rutiranje` is often acceptable. In broader product prose, `usmjeravanje` can read cleaner. |
| session | sesija | - | Established enough to keep in Serbian prose. |
| engine | pogon; mehanizam | engine | Translate only when the sentence stays natural. |
| live | uživo; u realnom vremenu | live | Keep English only when tied to a product term or fixed UI label. |
| setup | postavka; podešavanje | setup | Choose `postavka` for a whole working arrangement; `podešavanje` for a specific configuration step. |
| profile | profil | - | Usually already absorbed; do not over-translate. |
| stack | stack | sloj | Keep English in software-architecture prose unless the text is clearly non-specialist. |

## Avoid These Patterns

- Half-translated hybrids such as `desktop aplikacija`, `live feature-i`, `binar`, `delta promjena`, when a normal Serbian phrasing exists.
- Forced Serbian coinages for terms that still clearly live in English in the target field.
- Literal sentence-level calques copied from English source order.

## Quick Checks

Before finalizing, ask:

1. Is this an identifier or a concept?
Identifiers usually stay English.

2. Does educated Serbian already have a normal equivalent?
If yes, use it.

3. Would the Serbian form sound like a translation exercise rather than real technical prose?
If yes, keep English and clean the surrounding sentence.
