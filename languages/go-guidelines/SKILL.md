---
name: go-guidelines
description: Coding guidelines for Go (Go Proverbs, Effective Go, Code Review Comments, table-driven tests, go vet). Use when you write, change or review Go code (.go, go.mod). Do not use for other languages.
metadata:
  claude-paths:
    - "**/*.go"
    - "**/go.mod"
---

# Go Guidelines

## Go Proverbs

```text
Don't communicate by sharing memory, share memory by communicating.
Concurrency is not parallelism.
Channels orchestrate; mutexes serialize.
The bigger the interface, the weaker the abstraction.
Make the zero value useful.
interface{} says nothing.
Gofmt's style is no one's favorite, yet gofmt is everyone's favorite.
A little copying is better than a little dependency.
Syscall must always be guarded with build tags.
Cgo must always be guarded with build tags.
Cgo is not Go.
With the unsafe package there are no guarantees.
Clear is better than clever.
Reflection is never clear.
Errors are values.
Don't just check errors, handle them gracefully.
Design the architecture, name the components, document the details.
Documentation is for users.
Don't panic.
```

## References

- [Effective Go](https://go.dev/doc/effective_go)
- [Go Code Review Comments](https://go.dev/wiki/CodeReviewComments)
- [Google Go Style Guide](https://google.github.io/styleguide/go/)

## Specific

- A doc comment is a full sentence that starts with the name it documents:
  `// ParseAmount returns the amount in cents.` Each package has one package
  comment: `// Package billing ...`.
- Names are short and in MixedCaps. Write initialisms in one case: `ID`,
  `URL`, `HTTPClient`. Package names are short, lowercase, and not generic
  (no `util`, `common`, `helpers`). Do not repeat the package name:
  `billing.Invoice`, not `billing.BillingInvoice`.
- Return `error` as the last value. Add context when you return it:
  `fmt.Errorf("read config: %w", err)`. Check it with `errors.Is` and
  `errors.As`, not by comparing strings.
- Error strings start with a lowercase letter and have no final punctuation,
  because callers wrap them.
- Handle an error or return it, not both. An error that is logged and also
  returned is logged two times.
- Do not discard an error with `_` without a comment that says why.
- Handle the error first and return early. Keep the normal path at the left
  margin.
- Do not `panic` for an error that the caller can handle.
- `context.Context` is the first parameter, named `ctx`. Do not keep it in a
  struct.
- Keep interfaces small and define them in the package that uses them.
  Accept interfaces, return concrete types.
- For each goroutine, know how it stops. Pass `ctx` to it, and use
  `errgroup` when you wait for a group of goroutines.
- Do not use `init()` for side effects or package-level variables that
  change.
- Use generics only when the same code would otherwise be repeated for
  several types.

## Testing

- Write table-driven tests: a slice of cases with a `name`, the input and the
  expected output, run with `t.Run(tc.name, ...)`.
- A failure message shows the input, the value you got and the value you
  want: `ParseAmount(%q) = %v, want %v`. Use `cmp.Diff` (go-cmp) to compare
  structs.
- Call `t.Helper()` in test helpers.
- Use `t.Parallel()` only when the test shares no state that changes.

## Tooling

Use the tools of the project. When the project has none:

- `gofmt` (or `goimports`) on each file,
- `go vet ./...` and `staticcheck ./...` (or `golangci-lint run`),
- `go test -race ./...`,
- `go mod tidy` after you change dependencies.
