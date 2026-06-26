# Rustonomicon Issue Watch

The Rustonomicon warns that it is incomplete and that some outdated or missing
parts are tracked in the issue tracker. Treat this as part of the source model,
not as a footnote.

Issue tracker:

https://github.com/rust-lang/nomicon/issues

Snapshot checked: 2026-05-28.

Observed open issue count: 79.

High-signal open issue themes seen in the current issue list:

- follow-up work on existing issues
- clarification of dangling definitions
- exception-safety statement around `Box` versus standard docs
- macro interaction with `#![forbid(unsafe_code)]`
- phrasing and details around `Send` and `Sync`
- negative impl limitations for `!Send` and `!Sync`
- higher-ranked trait bound documentation clarity
- sequential consistency and atomics explanations
- unwinding clarification
- reachable undefined behavior discussion

When a user asks a delicate under-the-hood Rust question, refresh the issue
tracker before presenting the Nomicon as current truth.

