# Lab: reproduce an environment from `uv.lock`

**Goal.** Prove that `uv.lock` is enough to rebuild an environment: delete `.venv`, rebuild it with one
command, and see the same versions. Then make `pyproject.toml` and `uv.lock` disagree on purpose and read what
`--locked` and `--frozen` do.

This is a **lab**: it needs the real `uv` program and the internet. You check yourself against the model answer.

**Source.** Work in a new empty folder outside the course, for example `~/uvlab/legacy`. Create two files.
`requirements.txt`:

```text
# runtime
requests>=2.31,<3   # HTTP client
six==1.17.0
```

and `app.py`:

```python
import requests
import six

print("requests", requests.__version__)
print("six", six.__version__)
```

**Task.**

1. Bring uv in and import the requirements: `uv init --bare --python 3.11`, then `uv add -r requirements.txt`.
   Look at `pyproject.toml`. What happened to the comments of `requirements.txt`?
2. Run `uv run app.py`. Write down the two version lines, and run `uv pip list` to see all six packages.
3. Delete the environment: `rm -rf .venv`. Rebuild it with **one** command, `uv sync --locked`. Run
   `uv run app.py` again. Are the versions the same? Was anything resolved again or only installed?
4. Break the project on purpose. Edit `pyproject.toml` **by hand**: change `"six==1.17.0"` to `"six==1.16.0"`.
   Do **not** run `uv lock`. Now run `uv sync --locked` and read the error and its exit code (`echo $?`).
5. Run `uv sync --frozen`, then `uv pip list | grep six`. Which version is installed? What did `--frozen`
   ignore?
6. Fix it the honest way: `uv lock`, then `uv sync --locked`. What did each command print?
7. Optional: `uv export --no-hashes -o requirements.lock.txt` and read the file. Which line tells you that
   `idna` is there because of `requests`?

**What to write in `answer.md`.** (1) Your command sequence, (2) the error message of step 4 (the first
two lines are enough) and its exit code, (3) the version of `six` after step 5 and after step 6, (4) one
sentence: when would you use `--locked`, and when `--frozen`?
