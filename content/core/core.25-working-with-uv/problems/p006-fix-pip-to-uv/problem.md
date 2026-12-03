# Fix: translate pip commands to uv

A teammate wrote `pip_to_uv(command)`, which turns a pip-style command line into the matching uv
command (a table like the one in section 9 of the chapter). It has **bugs**. Copy `starter.py` to
`solution.py`, run the tests, read the failure messages, and fix the function.

The rules it must follow:

| pip command | uv command |
|---|---|
| `pip install requests flask` | `uv add requests flask` |
| `pip install -r requirements.txt` | `uv pip install -r requirements.txt` |
| `pip uninstall requests` | `uv remove requests` |
| `pip uninstall -y requests` | `uv remove requests` (the `-y` flag is dropped) |
| `pip freeze` | `uv pip freeze` |
| `python -m venv .venv` | `uv venv` |
| `python -m venv env` | `uv venv env` |
| anything else | `None` |

(The `-r` form keeps the pip interface on purpose: it installs from a file into the current environment
without editing `pyproject.toml`. The project way, `uv add -r requirements.txt`, is a different decision.)

Only change `pip_to_uv`. There are three separate bugs; each makes at least one test fail with a
message that points at it.
