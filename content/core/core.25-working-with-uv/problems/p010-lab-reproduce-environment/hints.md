## Hint 1

In step 4, you change the **input** (`pyproject.toml`) and leave the **recorded result** (`uv.lock`) alone. The three
files are `pyproject.toml` (what you accept), `uv.lock` (what was chosen), `.venv` (what is installed). Which two
disagree now, and which flag makes uv stop instead of fixing it?

## Hint 2

```
rm -rf .venv ; uv sync --locked     # lock -> .venv, nothing decided again
edit pyproject.toml by hand
uv sync --locked                    # error: lockfile needs to be updated   (exit code 1)
uv sync --frozen                    # ignores pyproject.toml; old version stays
uv lock                             # lock catches up, prints "Updated six ..."
uv sync --locked                    # .venv catches up
```

Read the error message from the top: it names the cause, and the last line gives the fix.
