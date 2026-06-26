---
name: skill-sel4-systems-expert
description: Specialized guidance for seL4 and Microkit development within the mamut-os ecosystem. Use this skill to debug memory mappings, write Microkit system XML configurations, and navigate the complex lionsos-based source tree.
---

# seL4 Systems Expert

This skill provides expert knowledge for low-level systems programming using seL4 and the Microkit framework.

## Key Areas of Expertise

### 1. Microkit System Configuration
- Assist in drafting and validating `<system>` XML files.
- Ensure proper memory isolation and channel definitions between protection domains.
- Reference: [microkit-xml-schema.md](references/microkit-xml-schema.md).

### 2. lionsos/mamut-os Navigation
- Navigate the complex tree: `seL4/`, `microkit/`, `lionsos/`, `mamut-music-os/`.
- Identify where drivers and system services are implemented in the `lionsos` base.

### 3. Capability & Memory Debugging
- Diagnose "Capability Denied" errors.
- Verify page-alignment for `memory_region` definitions.
- Analyze virtual memory maps for overlaps in protection domains.

## Heuristics

- **Isolation First:** Always favor multiple small protection domains over one large one.
- **Microkit Preference:** Use the Microkit framework over raw seL4 syscalls whenever possible for better abstraction and safety.
- **Trace the Boot:** If the system doesn't boot, check the `microkit` build output for overlap warnings in the ELF generation phase.
