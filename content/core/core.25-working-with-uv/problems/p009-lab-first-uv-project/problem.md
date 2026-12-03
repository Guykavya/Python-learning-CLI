# Lab: your first uv project

**Goal.** Create a uv project from an empty folder, add a library and a development library, run a
program and a test inside the managed environment, and read what uv wrote.

This is a **lab**: it needs the real `uv` program (and the internet for `requests`), so no automatic test
can check it. You check yourself against the list in the model answer.

**Source.** Install uv (chapter section 2; check with `uv --version`). Work in a **new, empty folder
outside this course's folders**, for example `~/uvlab`. Here is the program you will run, `main.py`:

```python
import requests


def main():
    print("requests version:", requests.__version__)


if __name__ == "__main__":
    main()
```

and the test, `test_main.py`:

```python
from main import main


def test_main_prints_a_version(capsys):
    main()
    assert capsys.readouterr().out.startswith("requests version:")
```

**Task.**

1. Create the project: `uv init --no-package hello-uv`, and `cd hello-uv`. List the files (`ls -a`).
2. Open `pyproject.toml`. Lower `requires-python` to `">=3.11"` (the oldest Python this course supports).
3. Run `uv add requests`. Look at `pyproject.toml` again: which line changed, and what does `>=` mean there?
4. Run `uv add --dev pytest`. In which table of `pyproject.toml` did it go?
5. Replace the content of `main.py` with the program above and save `test_main.py` next to it.
6. Run the program with `uv run main.py` and the test with `uv run pytest -q`.
7. Run `uv tree` and find a package you never asked for. Why is it installed?
8. Check `git status` (uv created a repository). Which of these would you commit:
   `.venv`, `uv.lock`, `pyproject.toml`, `.python-version`, `main.py`?

**What to write in `answer.md`.** (1) The exact command sequence you ran, (2) the `dependencies` and
`[dependency-groups]` part of your `pyproject.toml`, (3) the line printed by `uv run main.py`, (4) the name
of one transitive package from `uv tree` and who needs it, and (5) the list of files you would commit.
