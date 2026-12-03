## Hint 1

Do the steps in order and read each command's output before the next one. After step 3, open
`pyproject.toml` and compare it with how it looked before. Where would a library that only the tests need go,
and what option of `uv add` tells uv that?

## Hint 2

```
uv init --no-package hello-uv ; cd hello-uv
uv add requests          # edits dependencies, writes uv.lock, installs into .venv
uv add --dev pytest      # edits [dependency-groups] dev
uv run main.py           # runs inside .venv, no activate
uv run pytest -q
uv tree                  # who needs whom
```

If `uv run pytest` says `ModuleNotFoundError: No module named 'main'`, run it from the project folder (the folder
that contains `main.py`).
