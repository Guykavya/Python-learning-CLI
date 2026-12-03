## Approach

Answer the three questions in order: the order of the tools (and why the last tool decides whether
`ruff format --check` passes), the meaning of safe and unsafe with one real example each, and the habit of reading a
diff before applying unsafe changes.

## Code

No code for this problem. The model answer is in `answer.md`; the two commands are

```bash
uv run ruff check --fix
uv run ruff format
```

## Complexity

Not applicable.

## Another way

A different way to avoid the problem: let CI only **check** (`ruff check` and `ruff format --check`) and let each
developer fix locally in the right order. Or use pre-commit with the `ruff-check` hook (with `--fix`) listed
**before** `ruff-format`, since hooks run in the order of the config.
