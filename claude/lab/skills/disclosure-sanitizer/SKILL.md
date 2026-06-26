---
name: disclosure-sanitizer
description: Scan a change set or candidate publication for real-world identifiers that must be redacted before public disclosure — orgs, IPs, hostnames, internal paths, tokens, and payload snippets. Tuned to the hunters-portfolio content rules. Use before authoring a public summary, write-up, or external blog post derived from any work in this lab.
allowed-tools: Read, Grep, Glob
---

# disclosure-sanitizer

## What it does

Some lab work — research notes, security findings, recon outputs —
must be sanitized before any public mention. This skill scans
candidate text and highlights everything that looks like a real-world
identifier that the hunters-portfolio rules would forbid in a public
summary.

## Categories scanned

1. **Organization names** — capitalized multi-word company/agency names
   that aren't in the public-allowlist (the lab project names, vendor
   names already in upstream READMEs).
2. **Hostnames and domains** — `*.com`, `*.io`, `*.net`, `*.org`,
   `*.gov`, `*.edu`, plus internal-style suffixes (`.corp`, `.local`,
   `.internal`, `.lan`).
3. **IPv4 / IPv6** literals other than reserved ranges
   (`0.0.0.0/8`, `127.0.0.0/8`, `10.0.0.0/8`, `172.16.0.0/12`,
   `192.168.0.0/16`, `::1`, `fe80::/10`, doc ranges `2001:db8::/32`,
   `198.51.100.0/24`, `203.0.113.0/24`).
4. **Absolute paths** with home-dir or org-shaped segments
   (`/home/<name>/`, `/Users/<name>/`, `/srv/<org>/`, `/var/lib/<org>/`).
5. **Tokens / keys** — long base64/hex blobs (>20 chars) outside of
   code fences explicitly marked as examples.
6. **Email addresses** other than the project author's public contact.
7. **Payload snippets** — anything matching obvious exploit shapes
   (long URL-encoded blobs, raw shellcode, base64 ELF/PE prefixes).
8. **Vendor model numbers / firmware versions** beyond what's already
   public in the upstream repo READMEs.

## Procedure

1. Take the input as a path or a span of staged changes.
2. Run grep passes for each category against the input.
3. For each hit, classify:
   - `blocker` — must be removed or replaced with a placeholder before
     publication (real org, real IP, real token).
   - `concern` — could be public (a vendor name from a public README,
     a doc IP) but worth flagging.
   - `nit` — generic non-identifying text that triggered a heuristic.
4. Report file:line per hit.

## Output

Composition-friendly findings. The `hunters-disclosure-sanitizer`
agent composes this skill plus the project's own redaction policy
into a final go/no-go verdict.

## Related

- `hunters-disclosure-sanitizer` agent — final verdict.
- `bilingual-pair-diff` — companion content check for EN/SR drift.
- The lab CLAUDE.md and AGENTS.md never contain real-world identifiers;
  this skill is for downstream notes that might.
