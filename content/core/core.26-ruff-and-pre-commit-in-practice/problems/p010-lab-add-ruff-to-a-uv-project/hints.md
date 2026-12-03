## Hint 1

Ruff is a tool for you, the developer, not something your program needs to run. In core.25 you added `pytest` with
an option of `uv add`: use the same option here. After each command, read what Ruff printed before you touch the
file: the code at the start of each message says which rule it is, and `[*]` means a fix is available.

## Hint 2

```
uv add --dev ruff
uv run ruff check main.py                     # default rules: look which codes appear
(edit pyproject.toml: line-length and select)
uv run ruff check main.py                     # more codes now
uv run ruff check --fix --diff main.py        # read it
uv run ruff check --fix main.py               # safe fixes only
(by hand) is None, cache=None + if cache is None: cache = {}, remove "unused", shorten the print
uv run ruff format main.py
uv run ruff check main.py ; uv run ruff format --check main.py
```
