---
name: cpp-guidelines
description: Coding guidelines for C++ (C++ Core Guidelines, RAII, sanitizers, clang-tidy). Use when you write, change or review C++ code (.cpp, .cc, .h, .hpp, CMakeLists.txt). Do not use for C or other languages.
metadata:
  claude-paths:
    - "**/*.{cpp,cc,cxx,h,hh,hpp,hxx,ipp,inl}"
    - "**/CMakeLists.txt"
---

# C++ Guidelines

## Philosophy (C++ Core Guidelines)

```text
P.1: Express ideas directly in code.
P.2: Write in ISO Standard C++.
P.3: Express intent.
P.4: Ideally, a program should be statically type safe.
P.5: Prefer compile-time checking to run-time checking.
P.6: What cannot be checked at compile time should be checkable at run time.
P.7: Catch run-time errors early.
P.8: Don't leak any resources.
P.9: Don't waste time or space.
P.10: Prefer immutable data to mutable data.
P.11: Encapsulate messy constructs, rather than spreading through the code.
P.12: Use supporting tools as appropriate.
P.13: Use support libraries as appropriate.
```

## References

- [C++ Core Guidelines](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines)
  (the rule ids below, such as R.11, come from it)
- [Google C++ Style Guide](https://google.github.io/styleguide/cppguide.html),
  when the project follows it

## Specific

- Use the C++ standard that the project builds with, and the features of that
  standard: `std::string_view`, `std::span`, `std::optional`, and
  `std::expected` from C++23.
- Write the doc comment at the declaration, in the header, in the format of
  the project (`///` for Doxygen, or `//`). Say who owns the result, how long
  a pointer or reference stays valid, and if the function is thread-safe,
  when the signature does not show it.
- Manage each resource with RAII. Do not use a naked `new` or `delete`
  (R.11). Use `std::unique_ptr` by default (`std::make_unique`), and
  `std::shared_ptr` only when the ownership is really shared.
- A raw pointer or a reference never owns its object.
- Follow the rule of zero (C.20). When a class must define one special member
  function, define or `= delete` all five (C.21).
- Pass cheap types by value and other types by `const&` (F.16). Pass a
  parameter that the function keeps by value, then `std::move` it into place.
- Make variables `const` by default, and `constexpr` when the value is known
  at compile time (Con.1, Con.4, Con.5).
- Initialize each variable when you declare it (ES.20). Prefer `{}`
  initialization (ES.23).
- Use `enum class`, not a plain `enum` (Enum.3).
- Use named casts (`static_cast`), never C-style casts (ES.48, ES.49).
- Use `constexpr` variables and functions, not macros (ES.31).
- Use the standard algorithms and range-`for`, not hand-written index loops.
- Do not cause undefined behavior: no access out of bounds, no signed
  overflow, no dangling reference. Let the sanitizers find what you miss.
- Use one error model, the one of the project: exceptions, or error codes and
  `std::expected`. Mark a function `[[nodiscard]]` when its result must be
  checked. Make destructors and move operations `noexcept`.
- Do not share data that changes between threads without a lock. Use
  `std::scoped_lock` and `std::jthread` (CP.20, CP.25).
- Include what you use, in every file.

## Testing

- Use the test framework of the project (GoogleTest, Catch2, doctest).
- Feed several cases to one test: `TEST_P` with `INSTANTIATE_TEST_SUITE_P`
  in GoogleTest, `GENERATE` in Catch2.
- Run the tests with AddressSanitizer and UndefinedBehaviorSanitizer, and
  with ThreadSanitizer for concurrent code.

## Tooling

Use the tools and build presets of the project. When the project has none:

- `clang-format` for the layout,
- `clang-tidy` with the `bugprone-*`, `cppcoreguidelines-*`, `modernize-*`
  and `performance-*` checks,
- compiler warnings as errors: `-Wall -Wextra -Wpedantic -Werror` (or
  `/W4 /WX` on MSVC).
