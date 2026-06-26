# Rust Language Library Reference Index

Status: lab-local reference plugin index.

Primary local references should be resolved through the intended toolchain:

```bash
rustup +1.95 doc --path --book
rustup +1.95 doc --path --nomicon
```

On this machine these currently resolve to:

- `${HOME}/.rustup/toolchains/1.95-x86_64-unknown-linux-gnu/share/doc/rust/html/book/index.html`
- `${HOME}/.rustup/toolchains/1.95-x86_64-unknown-linux-gnu/share/doc/rust/html/nomicon/index.html`

Do not rely on plain `rustup doc --book` from an arbitrary directory: the root
lab default toolchain may differ from a Rust repo's pinned toolchain.

## Routing

- Use `rust-book-map.md` for safe Rust, beginner explanations, idioms, Rust 2024
  edition, Cargo, tests, ownership, borrowing, lifetimes, traits, modules, and
  error handling.
- Use `nomicon-map.md` for under-the-hood reasoning and unsafe-adjacent details.
- Use `nomicon-issue-watch.md` whenever Nomicon correctness is important.

Official online fallbacks:

- Rust Book: https://doc.rust-lang.org/stable/book/
- Rustonomicon: https://doc.rust-lang.org/nomicon/
- Nomicon issues: https://github.com/rust-lang/nomicon/issues

