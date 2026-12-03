# Lab: add Ruff to a uv project

**Goal.** Add Ruff to a small uv project as a development tool, configure it in `pyproject.toml`, and clean a
messy file until `ruff check` and `ruff format --check` both pass.

This is a **lab**: it needs the real `uv` and Ruff programs (and the internet to install Ruff), so no automatic test
can check it. You check yourself against the list in the model answer.

**Source.** Work in a **new folder outside this course's folders**, for example `~/rufflab`, with uv installed
(core.25). Create the project with `uv init --no-package rufflab` and `cd rufflab`. Then replace the content of
`main.py` with this messy file:

```python
import os, sys
import json

def area(r):
    if r == None:
        return 0
    return 3.14159 * r * r

def load(path, cache={}):
    unused = 1
    print("This line is much too long on purpose so that it passes the limit of eighty-eight characters.")
    return json.dumps(path)
```

**Task.**

1. Add Ruff as a **development** dependency with uv. Look at `pyproject.toml`: which table got the new line?
2. Run `uv run ruff check main.py` **before** adding any settings. Read the report. Which of the codes `F401`, `I001`,
   `B006`, `E711`, `E501`, `F841` appear with Ruff's default rule set? (Section 3 explains why some are missing.)
3. Add this to `pyproject.toml`, so that the project asks for the rules you want, then run `uv run ruff check main.py`
   again:

   ```toml
   [tool.ruff]
   line-length = 88

   [tool.ruff.lint]
   select = ["E", "F", "I", "B"]
   ```

   Write down every distinct code you see.
4. Run `uv run ruff check --fix --diff main.py` first, **read the diff**, then `uv run ruff check --fix main.py`
   (safe fixes only). Which findings are left?
5. Fix the rest by hand: the `== None`, the mutable default argument, the unused variable and the long line. (Ruff
   offers unsafe fixes for some of them; you may look at them with `--unsafe-fixes --diff`, but write the final
   fixes yourself.)
6. Run `uv run ruff format main.py` (the formatter goes **last**), then `uv run ruff check main.py` and
   `uv run ruff format --check main.py`.

**What to write in `answer.md`.** (1) The command that added Ruff and the table of `pyproject.toml` it landed in,
(2) the final `[tool.ruff]` and `[tool.ruff.lint]` settings, (3) the list of distinct rule codes from step 3,
(4) your final `main.py`, and (5) the last line printed by `uv run ruff check main.py`.
