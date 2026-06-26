---
name: srpski-tehnicki-lektor
description: Proofread, normalize, and rewrite Serbian technical prose, UI copy, and documentation with special care for established Serbian equivalents of technical terms. Use when Codex is asked to lektorise Serbian technical text, convert mixed Serbian-English copy into standard Serbian, translate English technical copy into Serbian, choose between Serbian and English technical terms, or prepare Cyrillic Serbian copy without literal calques.
---

# Srpski Tehnicki Lektor

## Overview

Use this skill to turn mixed, half-translated, or clumsy technical copy into standard Serbian.
Prefer established Serbian terms where they exist. Keep English only where Serbian lacks a settled term or where the text is naming a literal identifier.

## Workflow

1. Determine the target script and keep it consistent.
If the user explicitly asks for Cyrillic, write all prose in Cyrillic.
If the surrounding text is already consistently Cyrillic or Latin, keep that script unless told otherwise.

2. Split terms into three buckets before rewriting.
- Replace with Serbian: terms that have a settled Serbian equivalent in technical or educated general usage.
- Keep English: terms without a settled Serbian equivalent, or terms that are product names, protocol names, model names, commands, file paths, code identifiers, crate names, API names, and exact UI labels that must stay literal.
- Resolve by context: terms whose Serbian equivalent depends on whether the text is UI copy, documentation, source code commentary, audio/MIDI wording, or legal text.

3. Rewrite for meaning, not word-for-word symmetry.
Do not preserve English sentence structure.
Do not coin artificial Serbian forms just to avoid English.
Do not keep pseudo-Serbian calques when a normal Serbian expression exists.

4. Prefer standard Serbian phrasing over hybrid technical slang.
Example: write `aplikacija za radnu površinu`, not `desktop aplikacija`, when the context is ordinary prose.
Example: write `izvršna datoteka` or `izvršni program`, not `binar`, when the meaning is an executable artifact.

5. Preserve technical precision.
Do not translate code, CLI flags, protocol names, literal route paths, or repository identifiers.
Keep English when translation would reduce recognizability or introduce a non-standard local coinage.

6. When asked to explain changes, give a short terminology note.
List only the non-obvious replacements and why they changed.
Do not attach a glossary unless the user asked for one.

## Style Rules

- Use educated, contemporary Serbian.
- Avoid caricature, dialect imitation, and faux-local color.
- Use the simplest precise Serbian term that still sounds natural in context.
- Prefer context-sensitive Serbian over one fixed dictionary mapping.
- If uncertain whether a Serbian term is established, keep the English term and clean the surrounding prose instead.

## Translation Heuristics

- Treat nouns, adjectives, and compound phrases separately.
  `binary` may become `izvršna datoteka`, `izvršni program`, or `binarni` depending on role.
- Translate the concept, not the surface form.
  `desktop app` is usually `aplikacija za radnu površinu`, not a literal Serbianized `desktop`.
- In UI copy, prefer shorter established Serbian forms.
- In documentation, prefer fuller Serbian phrases if they improve clarity.
- In Rust or other programming-specific prose, keep ecosystem-native terms when Serbian has no stable equivalent.

## Reference

Read [references/terminologija.md](references/terminologija.md) when:
- a technical term may or may not deserve translation,
- you need examples of preferred Serbian equivalents,
- the text mixes software, audio, and UI vocabulary,
- you need a quick check on which terms usually stay English.
