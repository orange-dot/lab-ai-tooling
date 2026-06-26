# Rustonomicon Map

Source target: Rust 1.95 local docs, resolved by:

```bash
rustup +1.95 doc --path --nomicon
```

The Nomicon is useful for understanding unsafe Rust and the implementation
constraints behind safe APIs. It should not be treated as a reason to introduce
`unsafe` into a crate that forbids it.

## Use For

- aliasing and references
- lifetimes beyond beginner examples
- subtyping and variance
- drop checking and destructors
- ownership internals and resource cleanup
- uninitialized memory and initialization invariants
- layout, repr, FFI, and ABI-adjacent reasoning
- Send, Sync, atomics, and concurrency memory model topics
- unsafe abstraction design
- why safe APIs should expose borrowed views for hot paths

## Cross-Check Rule

Before relying on Nomicon details for delicate claims, also check:

- `nomicon-issue-watch.md`
- current https://github.com/rust-lang/nomicon/issues
- Rust Reference where normative language matters
- standard library docs for concrete type behavior

