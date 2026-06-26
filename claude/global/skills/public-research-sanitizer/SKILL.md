---
name: public-research-sanitizer
description: Convert sensitive internal research or operator notes into a publishable defensive summary without losing the defensive lesson. Use whenever lab content may go public — summaries, case notes, methodology notes, or blog material derived from hunters-portfolio, recon-ops, or similar work — and the source may contain target identifiers, secrets, internal hosts, raw evidence, or replayable commands. Run it before any external publication of research material.
allowed-tools: Read, Grep, Glob, Bash
---

# Public Research Sanitizer

## Overview

This skill turns private or raw research material into a public-safe summary without flattening the defensive lesson. Use it with `hunters-portfolio`, `recon-ops` review notes, and any future public research release.

The lab root is `${LAB_ROOT}/`; all `archives/`, `workspace/`, and `plugins/` paths in this skill and its references are relative to it.

## Workflow

1. Identify the release boundary first: public summary, sanitized case note, or methodology note.
2. Run a first pass with the `plugins/public-sanitizer` tooling to catch obvious risky strings.
3. Remove or generalize target identifiers, internal addresses, secrets, raw evidence, and replayable commands.
4. Preserve the defensive lesson, remediation framing, and disclosure posture.
5. Use explicit public status language instead of vague disclosure wording.

## Never Publish

- secrets or tokens
- real domain names when anonymization is required
- internal hostnames or private IP ranges
- replayable commands or exploitation recipes
- raw screenshots, logs, packet captures, or case bundles unless the release explicitly allows them

## References

- [public-boundaries.md](references/public-boundaries.md)

## Related

- Lab-local skill `disclosure-sanitizer` (in the lab's `.claude/skills/`)
  is the identifier-scanning pass tuned to the hunters-portfolio content
  rules; use it as the mechanical redaction check inside step 2–3. This
  skill owns the overall release shaping — boundary, framing, and what may
  be published at all.
