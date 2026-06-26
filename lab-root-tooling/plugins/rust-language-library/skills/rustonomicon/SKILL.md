---
name: "rustonomicon"
description: "Use for Rustonomicon navigation and unsafe-adjacent Rust reasoning, including aliasing, variance, drop, uninitialized memory, Send/Sync, atomics, FFI, layout, and unsafe abstraction design."
---

# Rustonomicon

Use the Rustonomicon for under-the-hood reasoning, not as a license to add
`unsafe` code.

Reference order:

1. `../../references/nomicon-map.md`
2. `../../references/nomicon-issue-watch.md`
3. Local Rust 1.95 docs from `rustup +1.95 doc --path --nomicon`
4. Online fallback: https://doc.rust-lang.org/nomicon/

Treat Nomicon claims as needing extra care. When correctness matters, cross-check
against current Nomicon issues, the Rust Reference, and standard library docs.

