---
name: "rust-under-the-hood"
description: "Use when a request asks how Rust works under the hood, especially ownership representation, references and slices, lifetimes, drop, layout, allocation, no-allocation API shape, and realtime-safe Rust boundaries."
---

# Rust Under The Hood

Use this skill for explanations that connect Rust surface syntax to runtime
representation and systems constraints.

Read:

- `../../references/rust-book-map.md` for the safe-language explanation.
- `../../references/nomicon-map.md` for unsafe-adjacent or memory-model depth.
- `../../references/nomicon-issue-watch.md` before relying on delicate Nomicon
  claims.

For realtime Rust review, keep the distinction explicit:

- owned storage types such as `String` and `Vec<T>` are useful at format and
  offline boundaries;
- borrowed views such as `&str`, `&[T]`, and `&mut [T]` are preferred for
  no-allocation hot-path APIs;
- lifetimes should encode that runtime views cannot outlive prepared storage.

