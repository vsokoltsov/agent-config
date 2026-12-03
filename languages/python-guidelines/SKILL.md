---
name: python-guidelines
description: Coding guidelines for Python (Zen of Python, PEP 8, Google docstrings, pytest, ruff). Use when you write, change or review Python code (.py, .pyi, pyproject.toml). Do not use for other languages.
metadata:
  claude-paths:
    - "**/*.py"
    - "**/*.pyi"
    - "**/pyproject.toml"
---

# Python Guidelines

## The Zen of Python

```text
Beautiful is better than ugly.
Explicit is better than implicit.
Simple is better than complex.
Complex is better than complicated.
Flat is better than nested.
Sparse is better than dense.
Readability counts.
Special cases aren't special enough to break the rules.
Although practicality beats purity.
Errors should never pass silently.
Unless explicitly silenced.
In the face of ambiguity, refuse the temptation to guess.
There should be one-- and preferably only one --obvious way to do it.
Although that way may not be obvious at first unless you're Dutch.
Now is better than never.
Although never is often better than *right* now.
If the implementation is hard to explain, it's a bad idea.
If the implementation is easy to explain, it may be a good idea.
Namespaces are one honking great idea -- let's do more of those!
```

## References

- [PEP 8](https://peps.python.org/pep-0008/) for style. The formatter decides
  the layout.
- [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html)
  for naming and docstrings.

## Specific

- Write docstrings in the Google format
  ([section 3.8](https://google.github.io/styleguide/pyguide.html#38-comments-and-docstrings)).
  Use `Args:`, `Returns:`, `Yields:` and `Raises:` only when they tell more
  than the names and type hints.
- Add type hints to every function signature. Use the modern syntax:
  `list[str]`, `dict[str, int]`, `X | None`. Use `Any` only at a real
  boundary, such as raw JSON.
- Use a dataclass (or the model library of the project, such as pydantic) for
  structured data. Do not use a dict or a tuple whose positions have a
  meaning. Use `frozen=True` when the data must not change.
- Do not use a mutable default argument (`def f(items=[])`). Use `None` and
  create the value in the function.
- Catch the narrowest exception that you can handle. Never use a bare
  `except:`. Keep the cause when you raise a new error:
  `raise ConfigError(...) from err`.
- Use `with` for each resource that must be closed: files, connections,
  locks.
- In `async` code, do not block the event loop: no synchronous I/O and no
  `time.sleep`. Use the async client of the library.
- Use `pathlib.Path` for file paths and f-strings for text.
- Use a comprehension for a simple transform. Use a loop when it needs more
  than one condition or has a side effect.
- Log through the logger of the project, not with `print`.

## Testing

### Test types

- **Unit tests** check a simple function or a component's contract in
  isolation.
- **Integration tests** check how the code connects to and uses a real test
  database. Start the database in Docker with Docker Compose or the Python
  `testcontainers` package.
- **Functional tests** run the full workflow from input to result. Set up all
  the infrastructure that the workflow needs, including Kafka topics and
  databases where applicable.

### pytest

- Use pytest. Put shared setup in fixtures, not in module-level globals.
- Feed several cases to one test with `pytest.mark.parametrize`. Give a case
  an id (`pytest.param(..., id="...")`) when its values do not explain it.
- Check errors with `pytest.raises(SomeError, match="...")`, so that the test
  also checks the message.
- Use the `tmp_path` and `monkeypatch` fixtures for files and environment
  variables, not manual cleanup.

## Tooling

Use the tools of the project. When the project has none:

- `ruff check` and `ruff format` for lint and format,
- mypy or pyright for types,
- pytest for tests.

Use the package manager that the lock file shows (`uv.lock`, `poetry.lock`).
