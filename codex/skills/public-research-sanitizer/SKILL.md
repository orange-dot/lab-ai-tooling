---
name: public-research-sanitizer
description: Use when converting sensitive internal research or operator notes into a publishable defensive summary, especially when the source may contain target identifiers, secrets, direct operator commands, or disclosure-sensitive detail.
---

# Public Research Sanitizer

## Overview

This skill turns private or raw research material into a public-safe summary without flattening the defensive lesson. Use it with `hunters-portfolio`, `recon-ops` review notes, and any future public research release.

## Workflow

1. Identify the release boundary first: public summary, sanitized case note, or methodology note.
2. Run a first pass with `public-sanitizer` to catch obvious risky strings.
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
