---
name: mamut-program-map
description: Resolve Mamut program vocabulary (EPM1, EPM2, Mamut EPM, mamut-music-os, mamut-platform, PC4, mioXM, AG03, Horizont/Pec/Baklja/Gravitacija) to the correct repo and repo pair in this lab. Use whenever the user mentions these terms — they are load-bearing and easy to confuse.
allowed-tools: Read, Glob
---

# mamut-program-map

## What it does

Turns user-facing Mamut program vocabulary into concrete repo paths so
cross-repo reasoning stops hallucinating.

## Canonical mapping

| Term | Canonical repo(s) | Notes |
|------|-------------------|-------|
| **EPM1** | `workspace/systems/mamut-sint-sw-remote-up-21-4` | Current playable software/runtime line. Rust Cargo workspace. |
| **EPM2** | `workspace/systems/mamit-sint-hw-remote-up-21-4` | Hardware line. **Typo is intentional** — it is `mamit`, not `mamut`. Do not "fix". |
| **Mamut EPM** | umbrella concept, both lines | Program, not a repo. |
| **mamut-music-os** | `workspace/systems/mamut-music-os-remote-up-21-4` | Active service tree. Lives under `systems/` (was under `product/` before the transfer). |
| **mamut-os (umbrella)** | `workspace/systems/mamut-os-remote-up-21-4` | Vendored seL4/Microkit/LionsOS/l4v/sel4test plus mamut-music-os. |
| **mamut-platform** | `workspace/platform/mamut-platform-remote-up-21-4` (docs-only thesis) | The heterogeneous mega-repo (diverter + lab + cosmosflink + durable-functions) survives only as `archives/mamut-platform-main.zip`; the live workspace repo is a docs-only platform thesis. |
| **PC4 Microkit Studio** | `workspace/systems/pc4-microkit-studio` | Host-first seL4-shaped studio control-plane; Rust Cargo workspace. |
| **mamut-diverter** | `workspace/systems/mamut-diverter-remote-up-21-4` | Postal/customs conveyor, unrelated to synth program. |
| **Horizont / Pec / Baklja / Gravitacija** | identity macros shared by EPM1 ↔ EPM2 | Resolved in `mamut-params` and `mamut-identity` crates of `mamut-sint-sw`. |
| **PC4 / mioXM / AG03 / AG06** | canonical rig references | PC4 = Kurzweil PC4 keyboard; mioXM = iConnectivity MIDI hub; AG03/AG06 = Yamaha audio interface. |

## Procedure

1. Match the user's term against the table above (case-insensitive, trim
   spaces, allow common plurals like "the EPMs").
2. Return the canonical workspace repo path(s).
3. If the term is a concept (like "Mamut EPM"), say so and return the set
   of repos it spans.
4. Refuse to invent mappings for unknown terms — ask the user to clarify.

## Pitfalls

- EPM2 hardware directory is `mamit-sint-hw-remote-up-21-4` with an `i`, not a
  `u`. This **must** be preserved when constructing paths.
- `workspace/platform/mamut-platform-remote-up-21-4` is a docs-only platform
  thesis. Do *not* confuse it with the old heterogeneous mega-repo (diverter
  + lab + cosmosflink + durable-functions) of the same name, which survives
  only as `archives/mamut-platform-main.zip`. Some of its subtrees now live
  as standalone workspace projects (`workspace/platform/durable-functions`,
  `workspace/systems/mamut-diverter-remote-up-21-4`).

## Related

- `studio-live-bridge-review` — apply authority model after resolving
  vocabulary.
- `hardware-software-pair-diff` — compare EPM1 ↔ EPM2 identity parity.
- `/mamut map` slash command.
