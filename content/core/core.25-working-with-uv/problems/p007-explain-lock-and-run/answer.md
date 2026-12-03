**1. Why two files.** `pyproject.toml` says what the project **accepts**: `requests>=2.31,<3` is a range, and
many versions fit it. `uv.lock` says what was **chosen**: for `requests` and for every package it needs
(`certifi`, `idna`, `urllib3`, ...) one exact version, where it came from, and a hash (a fingerprint) of each
file. The lock covers all platforms (Linux, macOS, Windows) at once. You never edit it by hand: uv writes it
when you run `uv add`, `uv remove` or `uv lock`.

Commit `uv.lock` together with `pyproject.toml`. If you do not, every person who clones the project resolves
the range again and gets whatever is newest that day. Today it works; next month a new release of a
dependency breaks the program on one machine only, and nobody can say which versions you tested. With the lock,
`uv sync --locked` gives every machine the same versions, checked by hash, and fails loudly if `pyproject.toml`
and the lock disagree. `.venv` is different: it is the installed **result**, big, tied to your machine, and
rebuilt from the lock, so it stays out of git.

**2. `uv run` instead of `activate`.** `activate` changes `PATH` for one terminal window, so `python` means the
environment's Python. It depends on you remembering: you can forget it, activate the wrong environment, or keep
it active after changing folders, and then run the program against the wrong libraries. `uv run main.py`
does three things each time: it finds the project, makes sure `.venv` exists and matches `uv.lock` (creating or
updating it when needed), and starts `.venv/bin/python main.py`. The terminal itself is not changed.

It is better because the check is automatic and is done **every time**: the program cannot run against a stale
environment, for example right after you pulled a teammate's change to the lock. `.venv` is still a normal
virtual environment, so `activate` still works if you want it; it is just not needed.

**Checklist: your answer should mention**
- [ ] ★ `pyproject.toml` holds ranges (what the project accepts); `uv.lock` holds the exact chosen versions of everything, with hashes
- [ ] ★ `uv run` finds the project, syncs `.venv` to the lock, and runs the command inside it, without changing the terminal
- [ ] Commit `uv.lock` (with `pyproject.toml`); `.venv` is rebuildable and is not committed
- [ ] Without the lock, each clone resolves again and can get different versions: the "works on my machine" problem
- [ ] `activate` depends on the human remembering it (wrong or forgotten environment); `uv run` checks every time
- [ ] The lock is written by uv, covers all platforms, and is never edited by hand

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
