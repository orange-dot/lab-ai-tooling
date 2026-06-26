# Rust Book Map

Source target: Rust 1.95 local docs, resolved by:

```bash
rustup +1.95 doc --path --book
```

The stable Rust Book text assumes Rust 1.90.0 or later and `edition = "2024"`.
For the audio atom codec lab, the active crate pins Rust 1.95 and should use
Rust 2024 edition.

## Use For

- setup, `rustup`, Cargo, project layout
- ownership, moves, borrowing, references, and slices
- structs, enums, pattern matching, methods
- modules, packages, crates, visibility
- collections and standard library basics
- error handling with `Result`, `Option`, and panic boundaries
- generics, traits, trait bounds, and lifetimes
- tests, integration tests, and documentation tests
- closures, iterators, smart pointers
- threads, message passing, shared-state concurrency
- unsafe introduction at the safe-language level only
- Rust 2024 edition expectations

## Chapter Routing

- Ch. 1-2: setup, Cargo basics, first program.
- Ch. 3-6: language basics, ownership, structs, enums, match.
- Ch. 7: packages, crates, modules, paths, visibility.
- Ch. 8-9: collections and error handling.
- Ch. 10: generics, traits, lifetimes.
- Ch. 11: tests.
- Ch. 12: CLI project structure.
- Ch. 13: closures and iterators.
- Ch. 15: smart pointers and drop.
- Ch. 16: fearless concurrency.
- Ch. 18-19: patterns and advanced features.
- Appendix E: editions.

Prefer this reference for beginner explanations before using the Nomicon.

