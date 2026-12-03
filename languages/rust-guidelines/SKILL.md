---
name: rust-guidelines
description: Coding guidelines for Rust (Rust API Guidelines, error handling, unsafe, Clippy, rustfmt). Use when you write, change or review Rust code (.rs, Cargo.toml). Do not use for other languages.
metadata:
  claude-paths:
    - "**/*.rs"
    - "**/Cargo.toml"
---

# Rust Guidelines

## Principles

Rust has no official Zen. These principles come from the Rust API Guidelines
and from common Rust practice.

```text
Make invalid states unrepresentable.
Put invariants in types, not in comments.
Return errors as values; panic only on bugs.
Borrow by default; take ownership only when the function keeps the value.
Keep unsafe code small, documented and behind a safe interface.
Treat compiler and Clippy warnings as errors.
```

## References

- [Rust API Guidelines](https://rust-lang.github.io/api-guidelines/) (the
  rule ids below, such as C-CASE, come from its checklist)
- [Rust Style Guide](https://doc.rust-lang.org/style-guide/), applied by
  rustfmt
- [Clippy lints](https://rust-lang.github.io/rust-clippy/master/)

## Specific

- Names follow C-CASE: `snake_case` for functions, variables and modules,
  `UpperCamelCase` for types and traits, `SCREAMING_SNAKE_CASE` for
  constants. Conversions are `as_`, `to_` and `into_` (C-CONV). Getters have
  no `get_` prefix (C-GETTER).
- Write `///` doc comments on items and `//!` on crates and modules. Add
  `# Errors`, `# Panics` and `# Safety` sections when they apply
  (C-FAILURE). An example in a doc comment is a test: use `?` in it, not
  `unwrap()` (C-QUESTION-MARK).
- Return `Result` for errors that the caller can recover from, and propagate
  them with `?`. A library crate has its own error type (often with
  `thiserror`). An application can use `anyhow` with `.context(...)`.
- Do not call `unwrap()` outside tests. Use `expect("...")` only for a real
  invariant, and say in the message why it holds.
- Use a newtype for ids and units (C-NEWTYPE), and an enum instead of a
  `bool` flag or a string with a fixed set of values (C-CUSTOM-TYPE).
- Take borrowed parameters (`&str`, `&[T]`, `impl AsRef<Path>`) and return
  owned values. Do not `.clone()` only to satisfy the borrow checker: change
  the structure first.
- Use iterators, not index loops.
- Do not use `_ =>` in a `match` on an enum of your crate, so that a new
  variant causes a compile error where it must be handled.
- Derive `Debug`, and `Clone`, `PartialEq`, `Eq`, `Hash` and `Default` when
  they have a meaning for the type (C-COMMON-TRAITS).
- Give items the smallest visibility (`pub(crate)` before `pub`). Mark a
  function `#[must_use]` when its result must be used.
- Avoid `unsafe`. When you need it, keep the block small, write a
  `// SAFETY:` comment that says why the invariants hold, and wrap it in a
  safe function.
- Do not hold a lock across an `.await`.

## Testing

- Put unit tests in a `#[cfg(test)] mod tests` in the same file, and
  integration tests in `tests/`.
- Feed several cases to one test: loop over an array of
  `(input, expected)` cases with an assert message that names the case, or
  use `rstest` with `#[case]` when the project has it.

## Tooling

Use the tools of the project. When the project has none:

- `cargo fmt --check`,
- `cargo clippy --all-targets --all-features -- -D warnings`,
- `cargo test` (it also runs the doc tests).
