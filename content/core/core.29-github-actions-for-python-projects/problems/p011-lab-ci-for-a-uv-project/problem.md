# Lab: CI for a uv project

**Goal.** Give a small uv project a CI workflow that runs Ruff and pytest, push it to **your own throwaway GitHub
repository**, read the run, break one step on purpose, and name the step that failed.

This is a **lab**: it needs a real GitHub account and a real run, so no automatic test can check it. You check yourself
against the list in the model answer. **It is optional.** If you have no GitHub account, or you prefer to stay offline, do
the **offline version** below (steps 1 to 4 only) and write that you did.

**Nothing in this course creates a repository, or pushes anything, for you.** You create the repository yourself, in your
own account, with a name like `ci-lab`, and you may delete it afterwards. Use a **throwaway** repository (public or
private), never a repository of your employer, and never this course's folder. **Do not paste tokens, passwords or secrets
anywhere**, not in the workflow, not in `answer.md`. This lab needs none: the workflow only reads the repository.

**Source.** Work in a **new scratch folder outside this course**, with uv installed (core.25):

```bash
mkdir -p ~/ci-lab-work && cd ~/ci-lab-work
uv init --lib ci-lab
cd ci-lab
uv add --dev pytest ruff
mkdir -p tests .github/workflows
```

`uv init` copies the name and e-mail from your `git config` into `authors` in `pyproject.toml`. If the repository will be
public, change that line to something made up before you push. Then write a function and a test:

```python
# src/ci_lab/__init__.py
def add(a, b):
    return a + b
```

```python
# tests/test_add.py
from ci_lab import add


def test_add():
    assert add(2, 3) == 5
```

and the workflow, in `.github/workflows/ci.yml`:

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read

jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v5
      - uses: astral-sh/setup-uv@v6
        with:
          enable-cache: true
      - name: Install the locked dependencies
        run: uv sync --locked
      - name: Ruff check
        run: uv run ruff check
      - name: Ruff format check
        run: uv run ruff format --check
      - name: Tests
        run: uv run pytest -q
```

**Task.**

1. **Read the workflow.** For each of the six steps, write one line: what it does, and which command you would type
   locally for it. Why is there a `checkout` step, and why is `permissions: contents: read` at the top?
2. Run **the same commands locally**, in this order: `uv sync --locked`, `uv run ruff check`, `uv run ruff format --check`,
   `uv run pytest -q`. All four must pass before you push. (The commands in `run:` are the commands you type.)
3. **Lint the workflow** without pushing: `uvx --from actionlint-py actionlint .github/workflows/ci.yml`. No output
   means no findings. Introduce a typo on purpose (for example `runs_on:` instead of `runs-on:`), read the message, and fix it.
4. **Offline version stops here.** For `answer.md`, write the final workflow and the one-line description of each step
   from step 1.
5. **Online version.** On GitHub create an **empty** repository in your own account. In your project folder:
   `git add .`, `git commit`, then follow the "push an existing repository" lines that GitHub shows you (a `git remote add`
   with **your** repository's address, and `git push`). Make sure `uv.lock` is committed (`--locked` needs it).
6. Open the **Actions** tab, open the run, and read the job from the outside in (chapter section 7.2): the run, the job, the
   steps. Every step should be green.
7. **Break one step on purpose.** Change `a + b` to `a - b` in `add`, commit and push. Read the run again: which step is
   red, what do the last lines of its log say, and which steps after it ran or were skipped?
8. Fix the code, push, and see the run turn green again.

**What to write in `answer.md`.** (1) The **final workflow file** (the whole `ci.yml`), (2) the **name of the step that
failed** in step 7 and the one line of its log that told you why (copy the line from **your own** run), and (3) one sentence
about the steps that came after the red one. In the offline version write (1) and the one-line description of each step, and
say that you did not push.
