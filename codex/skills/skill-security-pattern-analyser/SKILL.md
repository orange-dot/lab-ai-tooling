---
name: skill-security-pattern-analyser
description: AI-assisted defensive security research. Use this skill to identify recurring vulnerability patterns (WiFi, Email Auth) based on the Hunters Portfolio methodology, and to assist in drafting sanitized disclosure summaries.
---

# Security Pattern Analyser

This skill assists in defensive security research, pattern identification, and coordinated disclosure.

## Capabilities

### 1. Pattern Matching
- Scan configuration files and network layouts for known patterns like mDNS exposure or permissive SPF records.
- Reference: [vulnerability-patterns.md](references/vulnerability-patterns.md).

### 2. Sanitization & Disclosure
- Help transform raw case findings into sanitized public summaries.
- Apply the `hunters-portfolio` ethics and methodology to remove target identifiers.
- Suggest appropriate status labels (`🟢 COMPLETED`, `🟡 CVD_SUBMITTED`, etc.).

### 3. Methodology Support
- Guide the research process according to [hunters-portfolio/METHODOLOGY.md](forks/research/hunters-portfolio-main/METHODOLOGY.md).
- Ensure disclosure discipline and professional remediation framing.

## Heuristics

- **Pattern Over Exploit:** Focus on why the pattern is a systemic failure, not just how to trigger it.
- **Privacy First:** Never include real domain names or internal IP addresses in documentation intended for the portfolio.
- **Defensive Framing:** Always include a "Recommended Remediation" section in any finding summary.
