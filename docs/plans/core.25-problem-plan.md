# Problem plan: core.25 Working with uv (10 problems)

Status: WRITTEN and validated (2026-12-03): `./learn validate core.25` gives 10/10 valid. This file records what was built, in the same format as the other plans. Function style (`from solution import f`). Ids `core.25.p001` … `p010`, folder `pNNN-slug`.

Rules followed:
- Tests are pure Python and offline. They never run uv or touch the network. Real uv appears only in the chapter (captured with uv 0.13.12) and in the two LAB problems.
- Python features: up to core.20, plus `tomllib` (introduced in chapter section 4.3).
- Exactly one each of `assessment`: p003 trace, p006 fix, p007 explain, p008 build. The LABs (p009, p010) have none.
- The chapter is deliberately shorter than the big ones (narrow topic, tool chapter). It teaches the hands-on side and links to core.01 (Python versions) and core.13 (venv, pip, lock files) instead of repeating them.

| # | Title | Tier | Kind | Idea / what the tests check |
|---|---|---|---|---|
| 1 | Read pyproject.toml with tomllib | drill | code | read name, version, `requires-python`, dependencies from a TOML string |
| 2 | Names inside dependency specs | drill | code | split a spec into name, extras, range; normalise names |
| 3 | Trace: pyproject, lock and environment | drill | trace | `expected.txt`: which of the three files changes after each command |
| 4 | Model uv add on a dependency list | applied | code | replace by normalised name instead of adding a duplicate |
| 5 | Does the lock satisfy pyproject? | applied | code | check pinned versions against ranges (the `--locked` question) |
| 6 | Fix: translate pip commands to uv | applied | code | `fix`: broken pip-to-uv translation table |
| 7 | Explain: uv.lock and uv run | deep | explain | `explain`: written answer against a rubric |
| 8 | Build: requirements.txt to pyproject.toml | challenge | code | `build`: the conversion of chapter section 11 as code |
| 9 | Lab: your first uv project | applied | explain | real uv on the learner's machine; written answer |
| 10 | Lab: reproduce an environment from uv.lock | deep | explain | delete `.venv`, rebuild, compare versions; written answer |

Chapter outline (about 1,200 lines): 1 Why uv · 2 Install and check · 3 Python versions · 4 `uv init`, pyproject, tomllib · 5 `uv add`/`uv remove`, groups, resolver failure · 6 `uv run`, scripts with inline metadata · 7 Locking and syncing, `--locked` vs `--frozen`, upgrading, `--no-dev` · 8 `uvx` and `uv tool` · 9 pip to uv · 10 Traps · 11 Project: convert a requirements.txt project · Summary, Checklist, Further reading.

Cross-references added: core.01 (end of section 6) and core.13 (end of section 14) point to this chapter.
