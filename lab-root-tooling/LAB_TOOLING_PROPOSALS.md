# Lab Tooling Proposals

Reference document for future Claude Code sessions working in `work-base-20260421`.
Summarizes what each child project actually is, and proposes Claude Code plugins,
skills, subagents, and slash commands that would make development and research
in this lab faster and less error-prone.

Companion to `LAB_LAYOUT.md` (inventory) and `AGENTS.md` (layout rules).

> **Status note (2026-06).** The `forks/` layer was retired; the lab is now
> workspace-only. Briefs below that target the removed `forks/` snapshots or
> projects no longer in `workspace/` are kept only as design history. Retired
> in the purge: skills `snapshot-drift`, `go-mcp-stdio-server`, `lean4-lake-run`,
> `lean4-theorem-shape`, `megarepo-subroot-pick`, `obsidian-plugin-ts`,
> `codex-cli-prompt-contract`, `codex-cli-skill-sync`; commands `/snapshot-diff`,
> `/obsidian-dev`; subagents `snapshot-diff-reviewer`, `flink-job-reviewer`,
> `lean4-proof-reviewer`, `obsidian-plugin-reviewer`. Surviving tooling was repointed from `forks/<…>-main`
> paths to its `workspace/<…>` equivalent. The retired `.claude/` files are
> parked under `.claude/_retired/`.

---

## 1. Per-repo snapshot

One-paragraph reality check for each extracted project. Keep this accurate — it
is the map future sessions will use when the user names a project.

### forks/obsidian/

- **obsidian-claude-pkm-main** — PKM starter kit: an Obsidian vault template
  plus a full `.claude/` bundle (agents, skills, hooks, rules, output-styles,
  slash commands `/daily /weekly /push /onboard`). Not a TS plugin — it is a
  ready-made Claude Code config for a personal vault. Canonical source of good
  examples for what `.claude/skills/` and `.claude/agents/` should look like.
- **obsidian-learning-coach-main** — Obsidian TS plugin (esbuild + `manifest.json`
  + `versions.json`). Source-grounded explain/quiz/review workflows. Depends
  on a local `codex` CLI; the plugin builds structured Codex prompts from
  note content.
- **obsidian-research-operator-main** — Obsidian TS plugin. Local-first
  experiment orchestration: binds a vault folder to a workspace, creates
  experiment/run/decision notes, runs local commands via `/bin/bash`, captures
  git state per run. Same TS/esbuild shape as the other plugins.
- **obsidian-vault-translator-main** — Obsidian TS plugin. Vault-aware paired
  translation notes via local `codex`. Syncs vault-defined translator skills
  into the Codex skills root. Same TS/esbuild shape.

### forks/platform/

- **cooperations-main** — Go (1.24+) local-first orchestrator for Codex-CLI
  agents with `architect / implementer / reviewer / navigator` roles.
  Bubble Tea TUI, optional Gio GUI, on-disk task/handoff/artifact storage,
  per-task sandbox contract. Entry: `cmd/coop`.
- **mamut-platform-main** — Umbrella snapshot containing four heterogeneous
  components in one tree: `mamut-diverter/` (Rust/C/TS/Python), `mamut-lab/`
  (Rust research), `cosmosflink/` (Java/Scala/C# Flink pipeline),
  `durable-functions/` (.NET/Go/React Azure Durable Functions). No root
  build — each component is its own repo.
- **recon-ops-main** — Go defensive-recon toolkit under NDA. CLI + local web UI
  + SQLite-backed scan state + **stdio MCP server** (`internal/mcp`) + YAML
  profiles. Not an exploit framework. Entry: `cmd/recon-ops` (via `main.go`
  and `Makefile`).

### forks/product/

- **mamut-music-os-master** — Docs-only seed of the music OS line. Specifies
  runtime posture: seL4 + Microkit + LionsOS as the OS base, new music
  system above it. Authority lives in the protected stack, not Linux.

### forks/research/

- **hunters-portfolio-main** — Sanitized public portfolio of defensive security
  research (WiFi, gov email auth, bug bounty). Has its own `CLAUDE.md` with
  strict content rules: no real orgs, IPs, headers, credentials, or
  replayable playbooks. Pattern-level writing only. Includes Serbian-Cyrillic
  parallels (`-SR-CYRL.md`).
- **neuro-simbolic-main** — Go (1.25+) core engine + Lean 4 validation track.
  Self-improvement only accepted with machine-checkable proofs. Key
  subsystems: `internal/egraph`, `internal/synthesis` (CEGIS),
  `internal/rewrite`, `internal/knowledge`, `internal/lean`,
  `internal/verify` (anti-hack dual validation). Lake project under
  `validation/`. Smoke path: `bash scripts/smoke.sh`. Has its own
  `CLAUDE.md` with conventions.

### forks/systems/

- **ekk-runtime-main** — ~7100-line C coordination runtime with seL4-grade
  discipline (no malloc, no recursion, bounded loops, static config).
  Subsystems: `ekk_field`, `ekk_topology`, `ekk_heartbeat`, `ekk_consensus`,
  `ekk_module`. CMake + CTest smoke. Isabelle/AutoCorres session under
  `docs/isabelle/`.
- **lionsos-cnc-control-v2-fat-shark** — LionsOS + Microkit CNC-control
  appliance scaffold. Pi-side control plane uses seL4/Microkit/sDDF/LionsOS;
  MCU side is bare-metal hard-RT. Typed Pi↔MCU contract. Pi components:
  `job_ingress, state_core, planner, safety_coordinator, mcu_transport,
  session_store, observability`. Smoke: `py_compile meta.py` plus
  `cargo check` in `helpers/owon-native/`.
- **mamut-os-main** — Workspace-snapshot umbrella. Vendors full seL4,
  Microkit, LionsOS, l4v, sel4test, and mamut-music-os trees into one public
  repo. No root build; each subtree is its own upstream.
- **mamut-sint-sw-main** — **EPM1** Rust synth runtime (Cargo workspace with
  `xtask`). Crates like `mamut-params`, `mamut-patch`, `mamut-identity`.
  Patch truth lives in TOML. Sprints 1–4 done, Sprint 5 (live-performance
  hardening) in progress; plugin/editor work deferred. Identity vocabulary:
  `Horizont / Pec / Baklja / Gravitacija`.

### workspace/platform/

- **mamut-platform-remote-up-21-4** — Broader docs-only platform line.
  Thesis: *trusted performance platform for musical systems*. First wedge
  is studio-live bridge framed as a **trust** wedge, not a creative-tools
  one. ~24-document reading order under `docs/`. Contains `fantom/` and
  `yamaha/` flagship/vendor packs.

### workspace/systems/

- **mamit-sint-hw-remote-up-21-4** — **EPM2** hardware repo (note the typo
  `mamit` in the extracted dir name — preserve it). Desktop synth, external
  MIDI controller (assumed `Kurzweil PC4`), analog audio path, digital
  control. Has `hardware/`, `models/`, `fixtures/`, `sim/`, plus a Rust
  toolchain (`Cargo.toml`, `Dioxus.toml`) and Docker/k8s assets. Hardware
  continuation of the `EPM1` / `Mamut EPM` identity.
- **mamut-diverter-remote-up-21-4** — Full-stack postal/customs conveyor
  system. C firmware + Rust services + TS/React dashboard + Python sim +
  protobuf/gRPC. Bilingual docs (`docs/en/`, `docs/sr/`, `.sr.md` siblings).
  Specs under `spec/` are source of truth. Its own `CLAUDE.md` and
  `AGENTS.md`.
- **mamut-music-os-remote-up-21-4** — Live working copy of the music OS
  product: now ships service components under `components/` (control_port,
  midi_port, conductor, render_engine, output_engine) with `C` wire
  contracts under `include/mmo/`. x86 bootstrap proof retained; canonical
  bring-up path moving to `qemu_virt_aarch64` and `rpi3b`.
- **mamut-os-remote-up-21-4** — Working snapshot sibling of
  `mamut-os-main` (vendored seL4/Microkit/LionsOS/l4v/sel4test + music-os).
- **mamut-sint-sw-remote-up-21-4** — Working snapshot of `EPM1`. Adds
  `masnoca-claude.md` and `masnoca-codex.md` working notes not present in
  the fork.
- **pc4-microkit-studio-remote-up-21-4** — Host-first, spec-first seL4-shaped
  studio control-plane scaffold. Rust Cargo workspace with crates like
  `ipc-contracts`, `surface-in`, `designer-service`. PC4 rig is the first
  proving ground, not the whole product. Canonical loops: MIDI/control
  `PC4 ↔ mioXM ↔ host`, audio evidence `PC4 out → AG03/AG06 → host`.

---

## 2. Recurring patterns across the lab

These are the motifs that should drive tooling choices. A plugin or skill that
serves one is usually useful across several repos.

1. **seL4 / Microkit / LionsOS discipline** — ekk-runtime, lionsos-cnc-control-v2,
   mamut-os, mamut-music-os, pc4-microkit-studio. Authority boundaries, sDDF,
   typed IPC contracts, no Linux-host authority for trusted paths.
2. **Dual-snapshot stems (`-main` fork ↔ `-remote-up-21-4` workspace)** —
   mamut-os, mamut-sint-sw, mamut-music-os, mamut-platform.
   Divergence between the pair is the most important invisible state.
3. **Rust Cargo workspaces with `xtask`** — mamut-sint-sw, pc4-microkit-studio,
   mamit-sint-hw (partial).
4. **Go projects with local storage + MCP or TUI surfaces** — cooperations
   (Codex-CLI orchestrator), recon-ops (stdio MCP), and neuro-simbolic
   (proof-track research engine). None of the existing subagents covers Go cleanly.
5. **Obsidian TS plugins driven by a local `codex` CLI** — learning-coach,
   research-operator, vault-translator. All share the same
   `esbuild + manifest.json + versions.json` shape.
6. **Bilingual English/Serbian (often Cyrillic) docs** — mamut-diverter,
   hunters-portfolio, lab root. Already have
   `serbian-to-english-tech-translator`; there is no agent for the reverse
   direction or for drift checking between pairs.
7. **Lean 4 proof tracks alongside implementation** — neuro-simbolic,
   and conceptually ekk-runtime's Isabelle session. No Lean/Isabelle skill
   exists today.
8. **Protobuf/gRPC + multi-language clients** — mamut-diverter (`proto/mamut/`),
   potentially mamut-music-os wire contracts (`include/mmo/`).
9. **TOML as patch/config truth** — mamut-sint-sw patch model,
   mamut-diverter config (`config/defaults/`, `config/sites/`).
10. **Spec-first / docs-first posture** — mamut-music-os, mamut-platform,
    pc4-microkit-studio. Reading-order indices are load-bearing.
11. **Sensitive / NDA / disclosure material** — recon-ops (NDA), hunters-portfolio
    (sanitization rules). Content discipline is part of correctness here.
12. **CMake + C with verification session** — ekk-runtime (Isabelle),
    mamut-music-os components (future), seL4/LionsOS vendored trees.
13. **Heterogeneous mega-repos** — mamut-platform fork packs four unrelated
    stacks into one tree; navigating blind wastes effort.

---

## 3. Proposed plugins

Each plugin is a bundle under `.claude-plugin/` that can be dropped in at the
lab root to load a coherent set of skills, agents, commands, and hooks.
Order: highest leverage first.

### 3.1 `lab-navigator` (root-level plugin)

Purpose: turn the lab root from a passive map into an active entry point.

- Commands:
  - `/lab pick <project>` — resolve a bare name against both
    `forks/<theme>/<name>-main` and `workspace/<theme>/<name>-remote-up-*`,
    offer both, cd into the chosen one, and auto-read its `CLAUDE.md`
    and `AGENTS.md`.
  - `/lab inventory` — print the theme/project matrix from `LAB_LAYOUT.md`
    with a per-row indicator of which projects have their own CLAUDE/AGENTS,
    which have a smoke script, and which are docs-only.
  - `/lab smoke <project>` — dispatch to each project's canonical smoke
    path (CMake+CTest, `cargo check`, `scripts/smoke.sh`,
    `py_compile meta.py`, `make test`, etc.) — one table per file in a
    `PROJECT_SMOKES.md` registry the plugin maintains.
- Hook: session-init prints a one-screen inventory and flags any missing
  project against `LAB_LAYOUT.md`.
- Hook: pre-edit guard on `archives/*.zip` (read-only).

### 3.2 `snapshot-diff`

Purpose: make the fork-vs-workspace divergence a first-class view.

- Skill `snapshot-drift` — given a stem (e.g. `mamut-sint-sw`), diff the two
  snapshots, classify diffs as (a) content change, (b) new file in workspace,
  (c) doc-only, (d) CLAUDE/AGENTS change, and report a ranked summary.
- Command `/snapshot-diff <stem> [--paths <glob>]`.
- Subagent `snapshot-diff-reviewer` — uses `snapshot-drift` plus the two
  `CLAUDE.md`s to explain the divergence narrative, not just the bytes.

### 3.3 `seL4-workbench`

Purpose: aggregate the already-present `sel4-*` C/Rust agents and fill the
gaps around Microkit system descriptions, sDDF, and LionsOS component
wiring.

- Reuses existing: `sel4-systems-reviewer`, `sel4-rust-systems-reviewer`,
  `sel4-integrated-systems-reviewer`, `sel4-c-execution-optimizer`,
  `sel4-rust-execution-optimizer`, `c-systems-implementer`,
  `rust-systems-implementer`.
- Adds skill `microkit-system-description` — lint/author `.system` XML
  against Microkit conventions and the project's own authority model.
- Adds skill `sddf-driver-shape` — verify driver component structure
  against the sDDF contract (notification + shared-memory discipline).
- Adds skill `lionsos-component-wiring` — cross-check `Makefile`, component
  `.mk` includes, and `meta.py` against declared components.
- Applies in: ekk-runtime, lionsos-cnc-control-v2, mamut-os,
  mamut-music-os, pc4-microkit-studio.

### 3.4 `mamut-program-awareness`

Purpose: internalize the Mamut vocabulary so cross-repo reasoning stops
hallucinating.

- Loads a fact pack: EPM1 ↔ `mamut-sint-sw`, EPM2 ↔ `mamit-sint-hw`
  (preserved typo), the `Horizont / Pec / Baklja / Gravitacija` identity
  macros, the studio-live bridge thesis, PC4/mioXM/AG03 canonical rig.
- Skill `mamut-program-map` — when the user says "synth", "EPM", "platform",
  resolves to the correct repo pair.
- Skill `studio-live-bridge-review` — evaluates a design change against
  the authority model in `mamut-platform/docs/AUTHORITY_MODEL.md` and the
  host-boundary doc.

### 3.5 `obsidian-plugin-dev`

Purpose: shared discipline across the three TS plugins.

- Skill `obsidian-plugin-ts` — knows the esbuild + `manifest.json` +
  `versions.json` triad, enforces `minAppVersion`, validates command IDs.
- Subagent `obsidian-plugin-reviewer` — narrow per-file reviewer for
  `src/*.ts`, command registration, vault API misuse, and settings schemas.
- Skill `codex-cli-prompt-contract` — shared across learning-coach and
  vault-translator: verify that prompt assembly preserves source grounding
  and does not leak vault paths.

### 3.6 `go-workbench`

Purpose: close the Go gap. Cooperations, recon-ops, and neuro-simbolic are
Go-first and no current subagent specializes.

- Subagent `go-systems-reviewer` — table-driven tests, `errors.Is/As`,
  `context.Context` discipline, `sync` primitives, goroutine ownership.
- Subagent `go-systems-implementer` — mirrors the C/Rust implementer
  pattern.
- Skill `go-module-layout` — validates `cmd/ internal/ pkg/` boundaries.
- Skill `go-mcp-stdio-server` — specialized for recon-ops `internal/mcp`
  and any new MCP servers.

### 3.7 `proof-track` (Lean 4 + Isabelle)

Purpose: support neuro-simbolic's `validation/` lake project and ekk-runtime's
Isabelle session.

- Skill `lean4-lake-run` — run `lake build`, parse failures to file:line.
- Skill `lean4-theorem-shape` — verify a theorem's statement against a Go
  source term in `internal/lean/` (narrow, just IR translation sanity).
- Subagent `lean4-proof-reviewer` — narrow reviewer for a single `.lean`
  file.
- Skill `isabelle-autocorres-run` — optional, opt-in, runs only when
  Isabelle is installed.

### 3.8 `mcp-server-dev`

Purpose: both cooperations and recon-ops ship MCP surfaces; tooling around
them pays for itself twice.

- Skill `mcp-stdio-schema-lint` — validate tool schemas.
- Skill `mcp-tool-authority-boundary` — check that each exposed tool's
  blast radius is bounded (crucial for recon-ops under NDA).
- Subagent `mcp-server-reviewer`.

### 3.9 `bilingual-docs`

Purpose: mamut-diverter and hunters-portfolio (and this lab root) keep
English and Serbian versions in parallel. Drift is silent today.

- Skill `bilingual-pair-diff` — for each `.md` with a `.sr.md` or
  `-SR-CYRL.md` sibling, detect structural drift (missing headings,
  reordered sections).
- Command `/bilingual-check [--project <p>]`.
- Reuses existing `serbian-to-english-tech-translator`; adds the inverse
  direction as a separate subagent
  `english-to-serbian-tech-translator`.

### 3.10 `disclosure-hygiene`

Purpose: hunters-portfolio and recon-ops both have hard content rules.

- Skill `disclosure-sanitizer` — scans a change for real org names, IPs,
  domains, paths, tokens, and payload snippets; flags violations against
  the project's own CLAUDE.md content rules.
- Subagent `hunters-disclosure-sanitizer` — applies hunters-portfolio's
  specific rules (public-summary vs metadata-only, no placeholders, etc.).

### 3.11 `heterogeneous-megarepo` (for `mamut-platform-main`)

Purpose: four unrelated stacks in one tree — do not treat as one project.

- Skill `megarepo-subroot-pick` — infer per-subtree language and build
  system on entry (`cosmosflink` → Java/Scala/C# Flink; `durable-functions`
  → .NET + Go + React; `mamut-diverter` → Rust/C/TS/Python; `mamut-lab`
  → Rust).
- Subagent `flink-job-reviewer` (cosmosflink).
- Subagent `dotnet-durable-functions-reviewer` (durable-functions).

---

## 4. Proposed standalone skills (if not bundled)

Useful on their own, independent of plugin packaging.

| Skill | Primary targets | What it does |
|---|---|---|
| `toml-patch-schema` | mamut-sint-sw | Validate factory patches against the `mamut-patch` crate schema; flag macro drift. |
| `rust-cargo-workspace-inspector` | mamut-sint-sw, pc4-microkit-studio, mamit-sint-hw | Map crate graph, resolve `xtask` commands, spot unused members. |
| `protobuf-grpc-plumbing` | mamut-diverter, mamut-music-os (wire contracts) | Keep `proto/` in sync with Rust/Go/TS generated stubs. |
| `python-sim-fixture` | mamut-diverter `sim/`, mamit-sint-hw `sim/` | Fixture + pytest shape check; no network assumptions. |
| `kicad-schematic-sniff` | mamit-sint-hw `hardware/` | Lightweight heuristic (schematic/BOM/footprint pair exists); flags missing pairs. Does not require KiCad installed. |
| `linux-audio-docs-linter` | mamut-platform | Enforces the numbered reading-order and ADR workflow. |
| `adr-workflow` | mamut-platform, pc4-microkit-studio | Author ADRs per the project's declared ADR process; keep `docs/adrs/` index current. |
| `project-smoke-runner` | all | One entry point that knows each project's smoke path. |
| `dsp-rust-hot-path` | mamut-sint-sw engine crates | Hot-path review for DSP blocks — borrow/alloc-free in audio callbacks. |
| `hardware-software-pair-diff` | Mamut EPM (sw ↔ hw) | Cross-repo identity/contract parity check between `mamut-sint-sw` and `mamit-sint-hw`. |
| `lionsos-composition-catalog` | pc4-microkit-studio `crates/ipc-contracts` | Check composition catalog ↔ component wiring ↔ shared-region declarations. |
| `codex-cli-skill-sync` | obsidian-vault-translator, obsidian-learning-coach | Sync vault-defined skills into the local Codex skills root; idempotent. |

---

## 5. Proposed subagents (gap-filling only)

Listing only ones not already covered by the existing subagent roster.

- `go-systems-reviewer` / `go-systems-implementer` / `go-single-file-reviewer`
- `obsidian-plugin-reviewer` (narrow, per-file)
- `lean4-proof-reviewer` / `lean4-theorem-implementer`
- `hunters-disclosure-sanitizer`
- `mcp-server-reviewer`
- `snapshot-diff-reviewer`
- `english-to-serbian-tech-translator` (inverse of the existing one)
- `flink-job-reviewer`
- `dotnet-durable-functions-reviewer`
- `dsp-rust-hot-path-reviewer`

Already adequate (do not duplicate): the full `sel4-*` C and Rust set, the
`c-systems-implementer` and `rust-systems-implementer`, the
`supabase-csharp-*` set (not used in this lab but present), and
`serbian-to-english-tech-translator`.

---

## 6. Proposed slash commands and hooks

Slash commands (either via plugin or as standalone `.claude/commands/`):

- `/lab pick <project>`
- `/lab inventory`
- `/lab smoke <project>`
- `/snapshot-diff <stem>`
- `/new-snapshot <zip>` — unzip into the right theme, refuse on duplicate,
  update `LAB_LAYOUT.md`.
- `/bilingual-check [--project <p>]`
- `/mamut map <concept>` — e.g. `/mamut map EPM2` → `mamit-sint-hw` pair.
- `/proof check [--project neuro-simbolic]` — run `lake build` in
  `validation/`.
- `/obsidian dev <plugin>` — `npm install && npm run dev` wired to the
  right plugin folder.

Hooks (settings.json `hooks`):

- `SessionStart` → print lab inventory summary and any drift alarms.
- `PreToolUse/Bash` → guard: refuse `rm` against `archives/*.zip`.
- `PreToolUse/Write` → warn when writing to a `forks/` project (prefer
  `workspace/` for live edits); require explicit confirmation.
- `PostToolUse/Write` on `LAB_LAYOUT.md` → reminder to also update
  `CLAUDE.md` or `AGENTS.md` if theme rules changed.
- `UserPromptSubmit` matching `/new-snapshot` → call the `/new-snapshot`
  command's pre-check script.

---

## 7. Priority ranking

If building out tooling incrementally, do it in this order. Each tier pays
off before the next one becomes worth the cost.

**Tier 1 — navigation and snapshot literacy (always needed)**
- `lab-navigator` plugin
- `snapshot-diff` plugin
- `mamut-program-awareness` plugin

**Tier 2 — close language/authority gaps on hot repos**
- `go-workbench` (4 Go repos, none served today)
- `seL4-workbench` extras (Microkit system descriptions, sDDF, LionsOS
  wiring) — base `sel4-*` agents already exist
- `obsidian-plugin-dev` (3 plugins sharing the same shape)

**Tier 3 — specialist research and sensitive content**
- `proof-track` (Lean 4 + Isabelle)
- `disclosure-hygiene` (hunters-portfolio + recon-ops)
- `mcp-server-dev`

**Tier 4 — cross-cutting docs and megarepos**
- `bilingual-docs`
- `heterogeneous-megarepo` subtree-aware helpers
- DSP hot-path and hardware/software pair-diff skills

---

## 8. What not to build

- Generic seL4 or Microkit C/Rust reviewers — already covered by the
  existing `sel4-*` and `c-systems-implementer` / `rust-systems-implementer`
  subagents. New skills there should add Microkit/sDDF/LionsOS specificity,
  not re-review the same code.
- Anything that depends on a persistent root git history. The root
  currently has none (`AGENTS.md` §Commit & PR Guidelines). Tooling that
  assumes `git log` at the root will misbehave — only child projects have
  real history.
- Supabase C# tooling — the existing `supabase-csharp-*` agents do not
  apply to any project in this lab. Do not wire them into lab-root flows.
- A "universal build" at the root. There is no root build pipeline and
  forcing one would fight the layout.
