---
name: sddf-driver-shape
description: Verify an sDDF driver component's structure — notification topology, shared-memory queues, virtualizer split, and client contract. Use when reviewing or authoring a driver component in LionsOS/Microkit projects (mamut-music-os, pc4-microkit-studio, mamut-os/lionsos).
allowed-tools: Read, Grep, Glob
---

# sddf-driver-shape

## What it does

Audits that a driver component follows the sDDF (seL4 Device Driver
Framework) shape it claims to follow.

## sDDF baseline expectations

- **Driver ↔ Virt split**: driver component talks only to the virtualizer,
  not directly to clients. Any direct client binding is suspicious.
- **Queue discipline**: active/free ring pairs in shared memory, one per
  direction. Sizes are power-of-two. Head/tail indices are used
  strictly with seqlock or release/acquire semantics appropriate to the
  architecture.
- **Notification topology**: every queue pair has a matching
  notification channel. Missing a notification direction → silent
  stalls.
- **MMIO ownership**: only the driver maps device MMIO. Virtualizer and
  clients must not `<map>` device registers.
- **IRQ handling**: IRQ capability is held by the driver only. The
  driver acks explicitly; no client acks an IRQ.
- **No dynamic allocation** in driver code paths that run under IRQ.

## Reference points

- `workspace/systems/mamut-os-remote-up-21-4/lionsos/` — canonical
  LionsOS/sDDF source to reference.
- `workspace/systems/mamut-music-os-remote-up-21-4/components/` —
  in-flight components.

## Procedure

1. Identify the driver component (a PD in the `.system` file plus its
   source subtree).
2. List queue pairs and their notification partners.
3. Confirm virtualizer is the only client-facing PD.
4. Scan driver IRQ path for dynamic allocation, recursion, or
   unbounded loops — all violations of seL4-grade discipline.
5. Output a checklist with pass/fail per item and specific file:line
   evidence.

## Related

- `microkit-system-description` — for the PD wiring itself.
- `sel4-c-execution-optimizer` (existing agent) — for hot-path tuning
  once the shape is correct.
- `sel4-systems-reviewer` (existing agent) — for deeper authority
  checks.
