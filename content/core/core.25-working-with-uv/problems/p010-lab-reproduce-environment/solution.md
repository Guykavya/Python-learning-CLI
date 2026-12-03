## Approach

Treat the three files as a pipeline: `pyproject.toml` -> (`uv lock`) -> `uv.lock` -> (`uv sync`) -> `.venv`. Deleting
`.venv` only removes the last stage, so syncing rebuilds it exactly. Editing `pyproject.toml` by hand makes the
first stage newer than the second; `--locked` refuses to continue until you run `uv lock`, and `--frozen` pretends
the first stage did not change.

## Code

See the command sequence at the top of `answer.md`.

## Complexity

Not applicable.

## Another way

`uv run app.py` without flags would also have noticed the changed requirement and updated the lock itself, then
installed `six==1.16.0`: that is the convenient default. The flags exist for places where a silent update would
hide a mistake (CI) or where you want no network and no surprises (a build from a verified lock).
