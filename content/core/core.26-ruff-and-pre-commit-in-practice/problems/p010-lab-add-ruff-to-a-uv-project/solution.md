## Approach

Install, look, configure, look again, fix the safe things automatically, fix the rest by hand, format last. Reading
the output between the steps is the exercise: each code tells you which rule fired.

## Code

See the commands and the final `main.py` at the top of `answer.md`.

## Complexity

Not applicable.

## Another way

You could skip the install and use `uvx ruff check main.py`, which runs Ruff without adding it to the project. That
is fine for a one-off check, but the project would not record the Ruff version for the team: `uv add --dev ruff`
does, in `pyproject.toml` and `uv.lock`.
