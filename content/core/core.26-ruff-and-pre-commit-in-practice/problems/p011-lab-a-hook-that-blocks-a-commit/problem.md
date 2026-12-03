# Lab: a hook that blocks a commit

**Goal.** In a throw-away git repository, install a pre-commit hook that runs Ruff, watch it **refuse** a bad
commit, fix the file, and see the commit go through.

This is a **lab**: it needs the real `git`, `uv` (for `uvx pre-commit`) and the internet (pre-commit downloads Ruff
the first time), so no automatic test can check it. You check yourself against the list in the model answer.

**Privacy rule.** Do this in a **new folder outside this course's folders** (for example `~/hooklab`). Set the git
identity **only inside that repository** with `--local`, using a made-up name and address, never your real ones. Do
not paste your real name, e-mail, home folder path or any `git log` output with an author line into `answer.md`.

**Source.** Three files. First `.pre-commit-config.yaml` (pin the same `rev` as in the chapter, or the newest
release you can see):

```yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.17.6
    hooks:
      - id: ruff-check
```

Then `ruff.toml` (a settings file for Ruff: the same keys as `pyproject.toml`, without the `tool.ruff` prefix):

```toml
[lint]
select = ["F", "E711"]
```

And the bad file `bad.py`:

```python
import os


def check(value):
    return value == None
```

**Task.**

1. `mkdir hooklab && cd hooklab && git init`, then set the identity with
   `git config --local user.name "Lab Learner"` and `git config --local user.email "lab@example.invalid"`.
2. Create the three files above.
3. Install the hook: `uvx pre-commit install`. Look at the first lines of `.git/hooks/pre-commit`.
4. `git add -A` and `git commit -m "add bad file"`. Read the output: which hook failed, which rule codes did it print,
   and what did git do with your commit? Check with `git log --oneline` (what does it say?) and `git status`.
5. Fix `bad.py` by hand (remove the unused import and use `is None`), `git add -A`, and commit again.
6. Run `git log --oneline` once more. (This form shows a short id and the message, no author.)
7. Bonus: run `uvx pre-commit run --all-files`. What does it do that `git commit` did not?

**What to write in `answer.md`.** (1) The commands from steps 3 to 6, (2) the hook line of the failed run (the one
that ends in `Failed`) and the rule codes it listed, (3) what `git log --oneline` said after the failed commit,
(4) what `git log --oneline` showed after the good commit (the message only; the short id is machine-specific),
and (5) one sentence: why is a hook better than remembering to run Ruff?
