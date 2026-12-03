**The command sequence**

```bash
uv init --no-package hello-uv
cd hello-uv
ls -a
# edit pyproject.toml: requires-python = ">=3.11"
uv add requests
uv add --dev pytest
# write main.py and test_main.py
uv run main.py
uv run pytest -q
uv tree
git status
```

**`pyproject.toml` after the commands** (the version numbers are the ones PyPI had on the day the chapter
was written; yours will be newer):

```text
[project]
name = "hello-uv"
version = "0.1.0"
description = "Add your description here"
readme = "README.md"
requires-python = ">=3.11"
dependencies = [
    "requests>=2.34.2",
]

[dependency-groups]
dev = [
    "pytest>=9.2.0",
]
```

`uv add requests` changed the `dependencies` line: uv wrote `requests>=` followed by the version it installed,
a **lower bound** ("my code needs at least this"). The exact versions are not in this file but in `uv.lock`.
`uv add --dev pytest` put pytest in `[dependency-groups]`, group `dev`, because the program does not need
it to run, only the developer does.

**The program's output.** `uv run main.py` printed one line of the form

```text
requests version: 2.34.2
```

(the number is whatever your uv installed; on the author's machine it was 2.34.2).

**`uv tree`** on the author's machine showed that `requests` brought in `certifi`, `charset-normalizer`,
`idna` and `urllib3`. For example `idna` is installed because `requests` depends on it; you never asked
for it (a **transitive** dependency). The same tree showed `pytest (group: dev)` with `iniconfig`, `packaging`,
`pluggy` and `pygments` below it.

**Files to commit:** `pyproject.toml`, `uv.lock`, `.python-version`, `main.py` (and `test_main.py`,
`README.md`, `.gitignore`). **Not** `.venv`: it is rebuildable and already listed in `.gitignore`.

**Self-check list.** You are done when all of these are true:

- [ ] `uv init` created `pyproject.toml`, `.python-version`, `main.py`, `README.md`, `.gitignore` and a `.git` folder
- [ ] After the first `uv add` or `uv run`, a `.venv` folder and a `uv.lock` file exist
- [ ] `dependencies` contains `requests>=...` and `[dependency-groups]` has `dev = ["pytest>=..."]`
- [ ] `uv run main.py` prints a line starting `requests version:`; `uv run pytest -q` reports `1 passed`
- [ ] You never typed `activate`, and `which python` outside `uv run` is still your normal Python
- [ ] You can name one transitive dependency and say which package needs it
- [ ] Your commit list contains `uv.lock` and does not contain `.venv`

**Checklist: your answer should mention**
- [ ] ★ `uv add requests` writes a `>=` lower bound into `dependencies` and records exact versions in `uv.lock`
- [ ] ★ `uv add --dev pytest` goes into `[dependency-groups]` (dev), not into `dependencies`
- [ ] `uv run` runs the program and pytest inside the project `.venv` with no `activate`
- [ ] A transitive dependency (such as `idna` via `requests`) named with the package that needs it
- [ ] Commit `pyproject.toml`, `uv.lock`, `.python-version` and the code; never `.venv`

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
