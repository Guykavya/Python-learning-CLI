## Approach

Let uv do the three jobs (environment, installing, recording) and only read what it wrote. The order matters:
`uv init`, then dependencies, then code, then `uv run`.

## Code

See the command sequence at the top of `answer.md`.

## Complexity

Not applicable.

## Another way

You could have created the folder first and run `uv init --bare` inside it, then added `main.py` by hand. Or
edit the dependency lines in `pyproject.toml` yourself and let `uv run` lock and install them: the result is the
same, but `uv add` also chooses a sensible lower bound for you.
