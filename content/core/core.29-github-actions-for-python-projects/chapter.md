# Chapter 29: GitHub Actions for Python projects

In chapter 26 a hook checks your code **on your machine, before a commit**. That check is a promise you make to yourself: nothing stops a teammate from skipping it (`--no-verify`), and nothing proves that the project works on a **clean** machine, with the Python versions and operating systems your users have. **Continuous integration (CI)** closes that gap: on every push and pull request, a fresh computer in the cloud installs your project from scratch and runs the same checks. If they fail, everyone sees it, and a pull request can be blocked.

GitHub's CI system is **GitHub Actions**. You describe what to run in a YAML file inside your repository, `.github/workflows/something.yml`, and GitHub does the rest. This chapter teaches you to write those files for a Python project that uses uv, pytest and Ruff, and, just as important, to **reason about them without running them**, because a workflow can only run on GitHub's servers and each try is a push, a wait and a log to read.

So the chapter has a second theme: **model it in Python.** A workflow file is data (YAML becomes a dictionary), and most of its rules are small, precise algorithms: which events trigger it, how a matrix grows into jobs, which jobs run in what order, when a step is skipped, what a cache key is. We write each of them as a function, which makes the rules clear, and lets us **lint** a workflow and even **generate** one in the project at the end.

By the end of this chapter you reach three outcomes:

- You can **write a CI workflow for a uv project with a version matrix**.
- You can **explain why a secret is not available to a fork pull request**.
- You can **lint a workflow for unpinned actions and missing permissions**.

Along the way you will answer these questions:

- What are events, workflows, jobs, steps and runners, and which of them run in parallel?
- How does a matrix of two operating systems and three Pythons become six jobs, and what do `include` and `exclude` do?
- What does `needs` do when the job it needs **fails**?
- What is a cache key, and why does the lock file belong in it?
- How does `if:` decide whether a step runs, and why is a `!` at the start of one a YAML error?
- Why does `3.10` in a matrix become `3.1`, and why does Python's YAML parser read `on:` as `True`?
- What do `permissions`, secrets and `pull_request_target` have to do with someone else's code?
- How do I find mistakes in a workflow **before** I push it?

Prerequisites: core.25 (uv), core.26 (Ruff and pre-commit) and core.28 (builds and releases). swe.01 section 10 shows GitHub flow and a first workflow file; this chapter does not repeat it and stays with Python projects.

## How to use this chapter

- You need no GitHub account to read the chapter: **the workflow files are checked here with `actionlint`**, a real linter for workflow files that runs on your machine. The two lab problems at the end (p011 and p012) need a throwaway repository on GitHub, which is yours to create.
- **Every command output below was captured by really running it**: `actionlint` 1.7.12 (through `uvx --from actionlint-py actionlint`), and PyYAML, on Linux. Every workflow file shown in the chapter was passed through `actionlint` and gave **no findings** unless the text says it is broken on purpose.
- **We show no logs of runs.** A run happens on GitHub's servers, so the chapter has no real run to show, and it never invents one: no job timings, no log lines, no minute counts. When a number appears, it is labelled as an example for practice, and the real values come from your own runs (lab problem p012) and from GitHub's own documentation, which changes.
- **Names of actions and their versions change.** The examples use `actions/checkout@v5`, `actions/setup-python@v6`, `astral-sh/setup-uv@v6` and `actions/upload-artifact@v5`, the major versions that existed when this chapter was written. Check each action's page for the current one.
- **Machine-specific or time-specific values** are labelled: version numbers, and the commit hash that a tag pointed to on the day we looked.
- The tests of this module's problems model workflows as dictionaries, in pure Python. They never parse your YAML, never touch the network and never run a workflow.
- Where a block says "Predict the output", decide first, then open the hidden answer.

## Table of contents

1. [What Actions is: events, workflows, jobs, steps, runners](#1-what-actions-is-events-workflows-jobs-steps-runners)
2. [A first CI workflow: uv, Ruff and pytest](#2-a-first-ci-workflow-uv-ruff-and-pytest)
3. [Matrix builds](#3-matrix-builds)
4. [Caching and needs](#4-caching-and-needs)
5. [Conditions and outputs](#5-conditions-and-outputs)
6. [Secrets, permissions and fork pull requests](#6-secrets-permissions-and-fork-pull-requests)
7. [Finding mistakes, reading runs and counting minutes](#7-finding-mistakes-reading-runs-and-counting-minutes)
8. [Common traps](#8-common-traps)
9. [Project: a workflow generator and linter](#9-project-a-workflow-generator-and-linter)
10. [Summary](#summary)

## 1. What Actions is: events, workflows, jobs, steps, runners

### 1.1 Five words

| Word | What it is | In the file |
|---|---|---|
| **Event** | something that happens in the repository: a push, a pull request, a tag, a click, a timer | `on:` |
| **Workflow** | one YAML file in `.github/workflows/`; it starts when an event it listens to happens | the whole file |
| **Job** | a group of steps that runs on **one** machine; jobs run in **parallel** unless you order them | `jobs:` |
| **Step** | one command (`run:`) or one ready-made action (`uses:`), run **in order** inside a job | `steps:` |
| **Runner** | the machine that runs a job, chosen by a label such as `ubuntu-latest` | `runs-on:` |

Each job starts on a **brand-new** runner: nothing is left from other jobs, or from earlier runs. Files do not carry from one job to the next unless you pass them (artifacts, section 5; the cache, section 4). This is the whole point of CI, and also the source of most "works on my machine" surprises.

An **action** is a reusable step that somebody wrote and published in a git repository, called as `uses: owner/repo@version`. `actions/checkout` downloads your repository onto the runner (it is **not** there by default), `astral-sh/setup-uv` installs uv, `actions/setup-python` installs a Python.

### 1.2 A workflow is data

The file is YAML. Here is a small workflow, and what Python's YAML reader makes of it (PyYAML is a dependency of this course):

```python run
import yaml

text = """
name: CI
on:
  push:
    branches: [main]
  pull_request:
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v5
      - run: uv run pytest -q
"""
workflow = yaml.safe_load(text)
print(workflow)
print(list(workflow))
```
```text
{'name': 'CI', True: {'push': {'branches': ['main']}, 'pull_request': None}, 'jobs': {'check': {'runs-on': 'ubuntu-latest', 'steps': [{'uses': 'actions/checkout@v5'}, {'run': 'uv run pytest -q'}]}}}
['name', True, 'jobs']
```

Three things to notice. **Mappings become dictionaries, lists become lists, `- item` is a list entry.** The `steps` are a **list** of small dictionaries (a step has `uses`, or `run`, plus options such as `with`, `name`, `if`, `env`). And the second key of the workflow is **`True`**, not `'on'`: in the YAML version that PyYAML implements (1.1), the plain words `on`, `off`, `yes` and `no` are booleans, so the key `on:` becomes `True`. GitHub's own parser does not do that, but if **your** code reads a workflow with PyYAML (as our linter does), it must handle both: `workflow.get("on", workflow.get(True))`. This is the first of several YAML traps (section 8).

### 1.3 Which events start the workflow?

`on:` takes a word (`on: push`), a list (`on: [push, pull_request]`) or a mapping with options. For `push` and `pull_request`, `branches` lists the branches that count, using **glob patterns** (`*` and `?` as in `fnmatch`, chapter 17; GitHub also knows `**`); `branches-ignore` lists the branches that do not. A tiny model of these rules:

```python run
from fnmatch import fnmatchcase


def triggers(workflow, event, branch=None):
    """Does this event (and branch, for push and pull_request) start the workflow?"""
    on = workflow.get("on", workflow.get(True))        # YAML 1.1 turns the key on into True
    if isinstance(on, str):
        return on == event
    if isinstance(on, list):
        return event in on
    if event not in on:
        return False
    rules = on[event] or {}
    if branch is None:
        return True
    allowed = rules.get("branches")
    ignored = rules.get("branches-ignore", [])
    if allowed is not None and not any(fnmatchcase(branch, p) for p in allowed):
        return False
    return not any(fnmatchcase(branch, p) for p in ignored)


workflow = {True: {"push": {"branches": ["main", "release/*"]}, "pull_request": None}}
for event, branch in [("push", "main"), ("push", "release/1.2"), ("push", "feature/x"),
                      ("pull_request", "feature/x"), ("workflow_dispatch", None)]:
    print(f"{event:18s} {branch!s:12s} -> {triggers(workflow, event, branch)}")
```
```text
push               main         -> True
push               release/1.2  -> True
push               feature/x    -> False
pull_request       feature/x    -> True
workflow_dispatch  None         -> False
```

A push to `main` or to `release/1.2` starts the workflow; a push to `feature/x` does not (no match in `branches`); a pull request does, whatever its branch (`pull_request:` has no filter; for pull requests, `branches` would filter on the **target** branch, which this model does not distinguish). `workflow_dispatch` is the event of the "Run workflow" button, and it must be listed to exist. Problem p002 is this function.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw a vertical stack for one workflow file: 'on: push (branches main, release/*) + pull_request' at the top, then two boxes side by side labelled 'job: lint' and 'job: test', each box containing numbered steps (1 checkout, 2 setup-uv, 3 uv sync, 4 run). Each job box sits on its own small computer labelled 'runner (new, empty)'. Animate three events arriving at the top: 'push to main' (starts the workflow), 'push to feature/x' (bounces off with a no-entry sign), and 'pull request' (starts it). Show the two jobs running at the same moment."

## 2. A first CI workflow: uv, Ruff and pytest

### 2.1 The file

Put this in `.github/workflows/ci.yml`. It is the whole CI of a typical small project:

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
      - run: uv sync
      - run: uv run ruff check
      - run: uv run ruff format --check
      - run: uv run pytest -q
```

Read it top to bottom:

- `name` is the label shown in the Actions tab.
- `on` starts the workflow for a push to `main`, and for **any** pull request.
- `permissions: contents: read` limits what the workflow's automatic token may do (section 6). Write it in **every** workflow.
- One job, `check`, on `ubuntu-latest` (a runner label for a current Ubuntu image: the version behind `latest` changes over time).
- The steps. `actions/checkout@v5` puts the repository on the runner. `astral-sh/setup-uv@v6` installs uv (it can also install Python and a cache, below). Then four commands, **the same ones you run locally**: `uv sync` builds the environment from `pyproject.toml` and `uv.lock` (chapter 25), then Ruff checks, Ruff checks the formatting (chapter 26), and pytest runs.

Because `run:` lines are ordinary shell commands, **a workflow is only as good as the commands you can run on your machine first**. Get `uv sync && uv run ruff check && uv run pytest` green locally, then move them into the file.

### 2.2 Check it before you push

You do not need GitHub to find most mistakes. `actionlint` reads the file and reports errors, and it runs from `uvx`:

```bash
uvx --from actionlint-py actionlint .github/workflows/ci.yml
```

```text
(no output; exit code 0)
```

No output means no findings. (The first run downloads the tool; the version we used is 1.7.12.) Section 7 shows what its messages look like on a broken file. Run it on every workflow you write: it takes a second, and it replaces a push, a wait and a red cross.

### 2.3 A real workflow: this course's own CI

This repository has one. We show its top part (the file is read-only here; we did not change it), and the real `actionlint` result for the **whole file**:

```yaml
# Install the course from scratch with the real launchers and check that it runs,
# on Linux, macOS and Windows, with the oldest supported Python and the newest stable one.
name: CI

on:
  push:
    branches: [master, dev]
  pull_request:
  workflow_dispatch:

permissions:
  contents: read

concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true

jobs:
  install-and-test:
    name: ${{ matrix.os }} / Python ${{ matrix.python }}
    runs-on: ${{ matrix.os }}
    strategy:
      fail-fast: false
      matrix:
        # macOS is skipped for now (re-add macos-latest here when a Mac check is wanted again).
        os: [ubuntu-latest, windows-latest]
        python: ["3.11", "3.14"]
    steps:
      - uses: actions/checkout@v5

      - id: py
        uses: actions/setup-python@v6
        with:
          python-version: ${{ matrix.python }}
```

```bash
uvx --from actionlint-py actionlint .github/workflows/ci.yml
```

```text
(no output; exit code 0)
```

You can already read most of it: it runs on a push to `master` or `dev`, on every pull request, and by hand (`workflow_dispatch`). `concurrency` cancels an older run of the same branch when a new push arrives (section 5). The job `install-and-test` has a **matrix** over two operating systems and two Pythons, and the job name and `runs-on` use the matrix values with `${{ matrix.os }}`. The rest of the file (not shown) has the steps: `if:` conditions that choose the Linux or the Windows launcher (section 5), and the engine tests. The same checks that a learner could run by hand.

### 2.4 Runners

| Label | What it is |
|---|---|
| `ubuntu-latest` | Linux, the fastest and cheapest choice and the default for everything that does not need another OS |
| `windows-latest` | Windows: for code that touches paths, encodings or the shell (this course tests on it for that reason) |
| `macos-latest` | macOS: for code that must run on a Mac; it is the most expensive runner (section 7) |

Pin a version (`ubuntu-24.04`) if you need the OS image not to change under you; `-latest` moves when GitHub decides.

> **Predict the output.** In `ci_v1.yml`, you remove the `actions/checkout@v5` step. The next step `uv sync` runs on a new runner. What happens, and why?

<details><summary>Answer</summary>

It **fails**: the runner starts empty, and without the checkout step your repository (with its `pyproject.toml` and `uv.lock`) is not on it, so `uv sync` finds no project to install. The checkout is not automatic. Almost every workflow starts with it.

</details>

## 3. Matrix builds

### 3.1 One job, many combinations

Your users run Python 3.11, 3.12 and 3.13, on Linux and Windows. Writing six jobs by hand is silly; a **matrix** says it once. Each key of `matrix` is an **axis**, and GitHub makes **one job for every combination** (the cartesian product):

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read

jobs:
  test:
    name: Python ${{ matrix.python }} on ${{ matrix.os }}
    runs-on: ${{ matrix.os }}
    strategy:
      fail-fast: false
      matrix:
        os: [ubuntu-latest, windows-latest]
        python: ["3.11", "3.12", "3.13"]
        exclude:
          - os: windows-latest
            python: "3.11"
        include:
          - os: ubuntu-latest
            python: "3.14"
    steps:
      - uses: actions/checkout@v5
      - uses: astral-sh/setup-uv@v6
        with:
          python-version: ${{ matrix.python }}
      - run: uv sync
      - run: uv run pytest -q
```

Inside a job, `${{ matrix.python }}` and `${{ matrix.os }}` hold the values of **this** combination. The job name and even `runs-on` use them. Two options shape the product:

- **`exclude`** removes combinations that match **all** the keys of an entry (here: Windows with 3.11).
- **`include`** **adds**: an entry whose keys match existing combinations adds its extra keys to them; an entry that matches none becomes a **new** combination (here: Linux with 3.14, a version that the `python` axis does not list).

And `fail-fast: false` keeps the other combinations running when one fails (the default, `true`, cancels the rest at the first failure, which hides whether other versions fail too). Here is the whole rule as a function, and the combinations it produces for this file:

```python run
from itertools import product


def expand_matrix(matrix, include=(), exclude=()):
    axes = dict(matrix)
    combos = [dict(zip(axes, values)) for values in product(*axes.values())]
    combos = [c for c in combos
              if not any(all(c.get(k) == v for k, v in e.items()) for e in exclude)]
    for entry in include:
        matched = False
        for combo in combos:
            if all(combo[k] == v for k, v in entry.items() if k in axes):
                combo.update(entry)
                matched = True
        if not matched:
            combos.append(dict(entry))
    return combos


matrix = {"os": ["ubuntu-latest", "windows-latest"], "python": ["3.11", "3.12", "3.13"]}
exclude = [{"os": "windows-latest", "python": "3.11"}]
include = [{"os": "ubuntu-latest", "python": "3.14"}]
print(len(expand_matrix(matrix)), "combinations without exclude and include")
combos = expand_matrix(matrix, include, exclude)
print(len(combos), "with them:")
for combo in combos:
    print(" ", combo["os"], combo["python"])
print(expand_matrix({"python": ["3.11", "3.12"]}, include=[{"python": "3.11", "experimental": True}]))
```
```text
6 combinations without exclude and include
6 with them:
  ubuntu-latest 3.11
  ubuntu-latest 3.12
  ubuntu-latest 3.13
  windows-latest 3.12
  windows-latest 3.13
  ubuntu-latest 3.14
[{'python': '3.11', 'experimental': True}, {'python': '3.12'}]
```

2 × 3 = 6 combinations; exclude removes one (5); include adds one (6). The last line shows the other use of `include`: it **adds a key** (`experimental: True`) to the combination it matches, without making a new one. (This function models the rules as GitHub documents them; the only way to confirm the real expansion is to push and look at the run's job list, which lab problem p012 asks you to do.) Problem p001 is this function.

A limit to remember: GitHub caps the number of jobs one matrix may create (check the documentation for the number), and each job **costs minutes** (section 7). A matrix that is bigger than you can justify is a bill.

### 3.2 The YAML traps of a matrix

Version numbers in a matrix are the classic trap, because YAML decides what a bare `3.10` is:

```python run
print(yaml.safe_load('python: ["3.11", 3.12, 3.10]\nflag: yes'))
```
```text
{'python': ['3.11', 3.12, 3.1], 'flag': True}
```

The unquoted `3.12` is the **number** 3.12, and the unquoted `3.10` is the number 3.1: **a matrix over `[3.9, 3.10, 3.11]` tests Python 3.1**. Always **quote** versions: `["3.9", "3.10", "3.11"]`. And `yes` became `True`. `actionlint` sees the same thing: in the broken file of section 7 it says the matrix value has the type `number`.

### 3.3 Expanding `${{ ... }}`

The `${{ ... }}` markers are GitHub's **expression** syntax. Before a step runs, each marker is replaced by the value it names, looked up in a **context**: `matrix`, `github` (information about the event: `github.ref`, `github.event_name`), `env`, `secrets`, `needs`, `steps`, `runner`... A model that handles a dotted path, spaces inside the markers, and an unknown name:

```python run
import re


def lookup(path, context):
    value = context
    for part in path.split("."):
        if not isinstance(value, dict) or part not in value:
            raise KeyError(f"unknown context value: {path}")
        value = value[part]
    return value


def expand_expression(text, context):
    """Replace every ${{ path }} with the value found in the context."""
    def replace(match):
        return str(lookup(match.group(1).strip(), context))
    return re.sub(r"\$\{\{(.*?)\}\}", replace, text)


context = {"matrix": {"python": "3.12", "os": "ubuntu-latest"},
           "github": {"ref": "refs/heads/main", "event_name": "push"}}
print(expand_expression("Python ${{ matrix.python }} on ${{matrix.os}}", context))
print(expand_expression("ci-${{ github.ref }}", context))
try:
    expand_expression("${{ matrix.pythn }}", context)
except KeyError as error:
    print("KeyError:", error)
```
```text
Python 3.12 on ubuntu-latest
ci-refs/heads/main
KeyError: 'unknown context value: matrix.pythn'
```

In real Actions an unknown **name** gives an empty string at run time, with no error: the typo `matrix.pythn` would silently pass an empty Python version. This is why a linter is worth having: `actionlint` reports the typo (section 7). Our model raises instead, so a typo cannot hide. Problem p007 is this function with three bugs for you to fix.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw a 2 by 3 grid: the rows are os (ubuntu-latest, windows-latest) and the columns are python (3.11, 3.12, 3.13). Each cell is a small job card. Cross out the cell (windows-latest, 3.11) with the label 'exclude'. Add a seventh card below the grid, outside the table, at (ubuntu-latest, 3.14), labelled 'include: no existing cell matches, so a new job'. Next to the grid show a YAML line python: [3.9, 3.10, 3.11] with a red arrow turning '3.10' into '3.1' and the warning 'quote your versions'."

> **Predict the output.** A matrix has `os: [ubuntu-latest, windows-latest, macos-latest]` and `python: ["3.12", "3.13"]`, with `exclude: [{os: macos-latest}]`. How many jobs run?

<details><summary>Answer</summary>

**4.** The product is 3 × 2 = 6. The exclude entry has only the key `os`, and it matches **every** combination whose `os` is `macos-latest`: both of them. So 6 − 2 = 4 jobs: Linux and Windows, each with 3.12 and 3.13. An exclude entry removes every combination that matches **all its keys**, and fewer keys means more matches.

</details>

## 4. Caching and needs

### 4.1 Why cache

Every job starts empty, so every run downloads and installs every dependency again. A **cache** saves a folder at the end of a job, under a **key**, and restores it at the start of the next run that asks for the same key. Caching the installed packages (or uv's download cache) is the most common speed-up for a Python CI. With `astral-sh/setup-uv`, one option turns it on: `enable-cache: true`. The cache is keyed on the files that describe your dependencies, and the project's own README for the action tells which (check the page for your version).

### 4.2 What makes a good key

A cache is only correct if **the key changes exactly when the right contents change**. A key that is too stable (`uv-cache`) serves old packages forever. A key that changes on every run (a timestamp) never hits. The usual recipe: the **operating system**, the **Python version**, and a **hash of the lock file**. When the lock file changes (a new dependency, an upgrade), the hash changes, the key changes, and a fresh cache is built. A model, with `hashlib` (chapter 17):

```python run
import hashlib

lock = "version = 1\n[[package]]\nname = \"ruff\"\nversion = \"0.17.6\"\n"


def cache_key(os_name, python, lock_text):
    digest = hashlib.sha256(lock_text.encode()).hexdigest()[:12]
    return f"uv-{os_name}-{python}-{digest}"


print(cache_key("linux", "3.13", lock))
print(cache_key("linux", "3.13", lock))
print(cache_key("linux", "3.13", lock.replace("0.17.6", "0.17.7")))
print(cache_key("windows", "3.13", lock))
```
```text
uv-linux-3.13-71070ce6ea62
uv-linux-3.13-71070ce6ea62
uv-linux-3.13-273a413d10bd
uv-windows-3.13-71070ce6ea62
```

Same inputs, same key (lines 1 and 2: the cache is **hit**). One changed byte in the lock file (line 3), or another OS (line 4), gives a different key, so a different cache. A key is a **fingerprint** of what the cache depends on, the same idea as the version and the content hash in chapters 27 and 28. This is also why you **commit `uv.lock`** and install with `uv sync --locked`: the lock file makes the dependencies, and so the key, **deterministic**. (`--locked` fails if the lock file is out of date with `pyproject.toml`, a useful check in CI.) Problem p005 is `cache_key`.

### 4.3 Jobs in order: needs

Jobs run **in parallel** by default. `needs` makes a job wait for others, and it does **not** start if one of them did not succeed. Here is a workflow with four jobs. Lint first, then the test matrix, then a build that needs both, then a job that runs only on `main`:

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:
  workflow_dispatch:

permissions:
  contents: read

concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v5
      - uses: astral-sh/setup-uv@v6
        with:
          enable-cache: true
      - run: uv sync --locked
      - run: uv run ruff check
      - run: uv run ruff format --check

  test:
    needs: lint
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python: ["3.11", "3.13"]
    steps:
      - uses: actions/checkout@v5
      - uses: astral-sh/setup-uv@v6
        with:
          enable-cache: true
          python-version: ${{ matrix.python }}
      - run: uv sync --locked
      - run: uv run pytest -q

  build:
    needs: [lint, test]
    runs-on: ubuntu-latest
    outputs:
      version: ${{ steps.ver.outputs.version }}
    steps:
      - uses: actions/checkout@v5
      - uses: astral-sh/setup-uv@v6
      - id: ver
        run: echo "version=$(uv version --short)" >> "$GITHUB_OUTPUT"
      - run: uv build
      - uses: actions/upload-artifact@v5
        with:
          name: dist
          path: dist/

  announce:
    needs: build
    if: github.ref == 'refs/heads/main' && success()
    runs-on: ubuntu-latest
    steps:
      - run: echo "Built version ${{ needs.build.outputs.version }}"
```

(It also shows `concurrency` that cancels an older run on the same branch, `outputs` and `$GITHUB_OUTPUT` that pass a value from a step to other jobs, and an artifact: all explained in section 5.) `actionlint` finds nothing wrong with it. How do these jobs line up? Group them into **levels**: everything in a level can start once the earlier levels are done:

```python run
def job_levels(jobs):
    """jobs: {name: [needed jobs]} -> list of levels; each level can run in parallel."""
    remaining = {name: set(needs) for name, needs in jobs.items()}
    for name, needs in remaining.items():
        for other in needs:
            if other not in jobs:
                raise ValueError(f"job {name!r} needs unknown job {other!r}")
    levels, done = [], set()
    while remaining:
        ready = sorted(name for name, needs in remaining.items() if needs <= done)
        if not ready:
            raise ValueError("cycle between jobs: " + ", ".join(sorted(remaining)))
        levels.append(ready)
        done |= set(ready)
        for name in ready:
            del remaining[name]
    return levels


jobs = {"lint": [], "test": ["lint"], "build": ["lint", "test"], "announce": ["build"], "docs": []}
print(job_levels(jobs))
try:
    job_levels({"a": ["b"], "b": ["a"], "c": []})
except ValueError as error:
    print("ValueError:", error)
```
```text
[['docs', 'lint'], ['test'], ['build'], ['announce']]
ValueError: cycle between jobs: a, b
```

`lint` and an independent `docs` job start together; `test` waits for `lint`; `build` for both; `announce` for `build`. A **cycle** (`a` needs `b`, `b` needs `a`) can never start, and GitHub rejects such a file. Problem p004 is `job_levels`.

### 4.4 When a needed job fails

What if `test` fails? The jobs that need it are **skipped**, and the jobs that needed **those** are skipped too. A job that is skipped did not "succeed", so everything after it is blocked. You can override that with a condition (`if: always()`, section 5). A simulation, printing each job's result:

```python run
def run_jobs(jobs, fails, always=()):
    """Run jobs level by level. A job is skipped when a needed job did not succeed,
    unless it is in `always`. Returns {job: result} and prints each step."""
    result = {}
    for level in job_levels(jobs):
        for name in level:
            blocked = any(result[need] != "success" for need in jobs[name])
            if blocked and name not in always:
                result[name] = "skipped"
            elif name in fails:
                result[name] = "failure"
            else:
                result[name] = "success"
            print(f"{name:9s} needs {jobs[name]!s:18s} -> {result[name]}")
    return result


print("--- test fails")
run_jobs(jobs, fails={"test"})
print("--- test fails, announce uses always()")
run_jobs(jobs, fails={"test"}, always={"announce"})
```
```text
--- test fails
docs      needs []                 -> success
lint      needs []                 -> success
test      needs ['lint']           -> failure
build     needs ['lint', 'test']   -> skipped
announce  needs ['build']          -> skipped
--- test fails, announce uses always()
docs      needs []                 -> success
lint      needs []                 -> success
test      needs ['lint']           -> failure
build     needs ['lint', 'test']   -> skipped
announce  needs ['build']          -> success
```

In the first run, `docs` and `lint` succeed (they do not depend on `test`), `test` fails, and `build` and `announce` are skipped. In the second, `announce` has `if: always()`: it runs although `build` was skipped. (The simulation prints in level order, with `docs` before `lint` because the names are sorted inside a level; on GitHub, the jobs of one level run at the same time.) Problem p003 is this kind of prediction.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw five job boxes: lint, docs (no arrows into them), test (arrow from lint), build (arrows from lint and test), announce (arrow from build). Arrange them in columns by level and run an animation twice. First run: test turns red; build and announce turn grey with the label 'skipped (a needed job did not succeed)'; lint and docs stay green. Second run: the same, but announce has a small badge 'if: always()' and turns green anyway."

## 5. Conditions and outputs

### 5.1 `if:`

Any job or step can have an `if:` condition. If it is false, the step is **skipped** (not failed). The expression language is small: the contexts of section 3.3, **string literals in single quotes**, `==` and `!=`, `&&`, `||`, `!`, parentheses, and **status functions**:

| Function | True when |
|---|---|
| `success()` | no earlier step or needed job has failed (the **default** when you write no `if:`) |
| `failure()` | an earlier step or needed job has failed |
| `always()` | always: even after a failure or a cancel |
| `cancelled()` | the run was cancelled |

The default matters: **a step without `if:` has an invisible `success() &&` in front of it.** That is why steps after a failed step do not run. To run a cleanup or an upload of logs even after a failure, write `if: always()` (or `if: failure()` for a "tell me when it breaks" step). An evaluator for this language, small but complete enough for the real examples:

```python run
def tokenize(expr):
    tokens, i = [], 0
    while i < len(expr):
        ch = expr[i]
        if ch.isspace():
            i += 1
        elif expr.startswith(("&&", "||", "==", "!="), i):
            tokens.append(expr[i:i + 2])
            i += 2
        elif ch in "!()":
            tokens.append(ch)
            i += 1
        elif ch == "'":
            end = expr.index("'", i + 1)
            tokens.append(("str", expr[i + 1:end]))
            i = end + 1
        else:
            j = i
            while j < len(expr) and (expr[j].isalnum() or expr[j] in "._-"):
                j += 1
            if j == i:
                raise ValueError(f"unexpected character {ch!r} in {expr!r}")
            tokens.append(("word", expr[i:j]))
            i = j
    return tokens


def should_run(expr, context, status="success"):
    """Evaluate a small subset of GitHub's expression language."""
    tokens = tokenize(expr)
    pos = 0

    def peek():
        return tokens[pos] if pos < len(tokens) else None

    def take():
        nonlocal pos
        pos += 1
        return tokens[pos - 1]

    def operand():
        token = take()
        if token == "!":
            return not operand()
        if token == "(":
            value = or_expr()
            if take() != ")":
                raise ValueError("missing )")
            return value
        if isinstance(token, str):
            raise ValueError(f"unexpected {token!r}")
        kind, text = token
        if kind == "str":
            return text
        if peek() == "(":                                   # a function call
            take()
            if take() != ")":
                raise ValueError("missing ) after " + text)
            functions = {"success": status == "success", "failure": status == "failure",
                         "always": True, "cancelled": status == "cancelled"}
            return functions[text]
        return lookup(text, context)

    def comparison():
        left = operand()
        while peek() in ("==", "!="):
            op = take()
            right = operand()
            left = (left == right) if op == "==" else (left != right)
        return left

    def and_expr():
        left = comparison()
        while peek() == "&&":
            take()
            right = comparison()
            left = bool(left) and bool(right)
        return left

    def or_expr():
        left = and_expr()
        while peek() == "||":
            take()
            right = and_expr()
            left = bool(left) or bool(right)
        return left

    result = or_expr()
    if pos != len(tokens):
        raise ValueError(f"unexpected {tokens[pos]!r} in {expr!r}")
    return bool(result)


ctx = {"github": {"ref": "refs/heads/main", "event_name": "push"}}
for expr, status in [("github.ref == 'refs/heads/main'", "success"),
                     ("github.ref == 'refs/heads/main' && success()", "failure"),
                     ("failure() || github.event_name == 'push'", "success"),
                     ("always()", "failure"),
                     ("!cancelled()", "failure"),
                     ("!(github.event_name == 'push') || failure()", "success")]:
    print(f"{expr:50s} status={status:8s} -> {should_run(expr, ctx, status)}")
```
```text
github.ref == 'refs/heads/main'                    status=success  -> True
github.ref == 'refs/heads/main' && success()       status=failure  -> False
failure() || github.event_name == 'push'           status=success  -> True
always()                                           status=failure  -> True
!cancelled()                                       status=failure  -> True
!(github.event_name == 'push') || failure()        status=success  -> False
```

Read the lines against the table: the second is `False` because `success()` is false after a failure, although the branch is `main`; the fourth is `True` whatever the status; the sixth is `False` because the first part (`!(... == 'push')`) is false and `failure()` is false in a successful run. This is a **recursive descent** parser: one function per precedence level (`||` loosest, then `&&`, then comparison, then `!` and parentheses), each calling the one below. Problem p008 is `should_run`.

**Two YAML traps for `if:`.** A value that **starts with `!`** is a YAML tag, so `if: !cancelled()` is a YAML error, not a condition; and a value with a colon-space inside needs quotes. We tried it with PyYAML:

```python run
try:
    yaml.safe_load("if: !cancelled()")
except yaml.YAMLError as error:
    print(type(error).__name__, "-", str(error).splitlines()[0])
print(yaml.safe_load('if: "!cancelled()"'))
print(yaml.safe_load("if: ${{ !cancelled() }}"))
```
```text
ConstructorError - could not determine a constructor for the tag '!cancelled()'
{'if': '!cancelled()'}
{'if': '${{ !cancelled() }}'}
```

Quote it, or wrap it in `${{ ... }}`: both work (GitHub accepts `if:` with or without the markers). In the broken file below, `actionlint` also catches `=` written instead of `==`.

### 5.2 Outputs and artifacts: passing things between steps and jobs

Steps **in one job** share the runner's disk and can pass small values through a file named by `$GITHUB_OUTPUT`: a step with an `id` writes `name=value` lines to it, and later steps read `${{ steps.ID.outputs.NAME }}`. To make a value **leave the job**, declare it under the job's `outputs:`, and other jobs read it as `${{ needs.JOB.outputs.NAME }}` (see `build` and `announce` in the file of section 4.3). The old way, `echo "::set-output ..."`, is deprecated, and `actionlint` says so. **Files** move between jobs as **artifacts**: one job uploads (`actions/upload-artifact`), a later one downloads (`actions/download-artifact`), because the next job starts on an empty machine. The built wheel of chapter 28 is the typical artifact.

### 5.3 concurrency

`concurrency: group: ci-${{ github.ref }}, cancel-in-progress: true` means "at most one run per group; a new run cancels the older one in progress". With the branch in the group name, pushing twice quickly runs only the newer commit's checks. It saves minutes. Do **not** use it for a release or deployment workflow, where cancelling halfway may leave a mess.

> **Predict the output.** `should_run("failure() && github.ref == 'refs/heads/main'", ctx, "success")` with the context of the example above. True or False, and which part decides it?

<details><summary>Answer</summary>

**False.** With status `success`, `failure()` is false, and `&&` needs both sides true. (The second part is true, but `&&` does not care once one side is false.) The condition describes "main **and** something already broke", which is not the case in a successful run.

</details>

## 6. Secrets, permissions and fork pull requests

### 6.1 Secrets

A **secret** is a value you store in the repository's settings (Settings, Secrets and variables, Actions): an API token, a password. A workflow reads it as `${{ secrets.NAME }}`. GitHub **masks** a secret in the logs (shows `***`), but masking is a **convenience, not protection**: a step can transform the value (reverse it, split it) and print it in a form that is not masked, and any step that runs your code can send it anywhere. So:

- Give a secret only to the **step that needs it** (`env:` on that step), not to the whole job or workflow.
- Never `echo` it, and never write it to a file that becomes an artifact.
- Remember that **anyone who can change the workflow, or the code it runs, can read the secret.** Which brings us to the question of whose code runs.

### 6.2 The automatic token and `permissions`

Every run gets a short-lived token, `GITHUB_TOKEN`, so that the workflow can talk to the repository (comment on an issue, upload a release). What it may do is set by `permissions`. The **safest** habit is least privilege: at the top of **every** workflow,

```yaml
permissions:
  contents: read
```

and then give **more** only to the one job that needs it, and only the one right:

```yaml
    permissions:
      id-token: write      # only the publish job
```

This is the publish job of the release workflow, which uses the **trusted publishing** of chapter 28 (no stored token: the job proves its identity to PyPI with a short-lived token that GitHub creates for it, and `id-token: write` is the permission for that). `actionlint` is happy with it:

```yaml
name: Release

on:
  push:
    tags: ["v*"]

permissions:
  contents: read

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v5
      - uses: astral-sh/setup-uv@v6
      - run: uv build
      - uses: actions/upload-artifact@v5
        with:
          name: dist
          path: dist/

  publish:
    needs: build
    runs-on: ubuntu-latest
    environment: pypi
    permissions:
      id-token: write
    steps:
      - uses: actions/download-artifact@v5
        with:
          name: dist
          path: dist/
      - uses: pypa/gh-action-pypi-publish@release/v1
```

It listens to **tags** that start with `v` (the release routine of chapter 28 tags the commit), builds in one job, and publishes in a second that `needs` the first and has `environment: pypi`. An **environment** is a named target in the repository settings; it can require a human to approve the job before it starts, and it limits where a secret or a trusted-publisher setting applies. The job **downloads** the files the build job uploaded, because the publish job runs on its own empty runner.

### 6.3 Whose code is it? Fork pull requests

Public repositories get pull requests from **forks**: copies owned by strangers. A pull request changes **the code and the workflow files** that would run. If a stranger's pull request could run with your secrets, they could write a step that prints them. So GitHub's rules are:

| Event | Whose workflow file runs | Secrets | Token |
|---|---|---|---|
| `pull_request` from a **fork** | the one in the pull request's merge result | **not available** | **read-only** |
| `pull_request` from a branch of the **same** repo | same | available | as set by `permissions` |
| `pull_request_target` | the one on the **base** branch (your trusted code) | **available** | **read and write** by default |

(These are the rules as documented when this chapter was written; the GitHub documentation is the authority and does change details.) This explains why **a fork pull request has no secrets**: it runs untrusted code, so it gets none. Your normal CI (lint and tests) does not need any, so `pull_request` is the right event for it.

`pull_request_target` exists for jobs that **must** write to the pull request (label it, comment on it). It is **dangerous** when combined with a **checkout of the pull request's code** (`ref: ${{ github.event.pull_request.head.sha }}`) followed by running that code (tests, build scripts, even `pip install .`): then a stranger's code runs **with your secrets and a write token**. The rule: a `pull_request_target` workflow must **never check out and run the pull request's code.** Our linter (section 9) flags exactly this combination.

### 6.4 Pinning actions

`uses: actions/checkout@v5` means "the code that the tag `v5` points to **today**". Tags can **move**: the maintainer moves `v5` to each new compatible release (that is the point of the major tag), and a compromised account could move it to malicious code that then runs in **your** workflow, with your secrets. Three levels of care:

| Written as | What it means | Risk |
|---|---|---|
| `actions/checkout@main` | the **latest** commit of a branch | highest: changes with every commit |
| `actions/checkout@v5` | a tag: moves with each release | the common choice, accepted for trusted publishers |
| `actions/checkout@<40-hex commit id>` | **one exact commit**: never moves | lowest: you control when it changes |

For example, when we looked, the tag `v5` of `actions/checkout` pointed to the commit `fbc6f3992d24b796d5a048ff273f7fcc4a7b6c09` (**time-specific**: tags move, and it will have changed). The pinned form is written with the tag in a comment:

```yaml
      - uses: actions/checkout@fbc6f3992d24b796d5a048ff273f7fcc4a7b6c09  # v5.1.0
```

Pinning to a hash is the recommended practice for sensitive workflows (anything with secrets or publishing), with a tool or a bot (for example Dependabot's `github-actions` ecosystem) to propose updates. At the very least, **never use a branch name** like `@main` or `@master`. Our linter flags these.

### 6.5 A linter of our own

`actionlint` finds syntax and typing mistakes. **Policy** (least privilege, pinning, secrets in `echo`) is yours to check, and it is a few lines of Python over the dictionary:

```python run
def lint_workflow(wf):
    """Return a sorted list of problems found in a workflow dict."""
    issues = []
    on = wf.get("on", wf.get(True))
    triggers = [on] if isinstance(on, str) else list(on or [])
    if "permissions" not in wf:
        issues.append("no top-level permissions (the token gets the default rights)")
    uses_checkout = False
    for job_name, job in wf.get("jobs", {}).items():
        for number, step in enumerate(job.get("steps", []), start=1):
            where = f"job {job_name!r} step {number}"
            action = step.get("uses")
            if action and not action.startswith("./"):
                name, _, ref = action.partition("@")
                if ref in ("main", "master", ""):
                    issues.append(f"{where}: {action} is not pinned (uses a moving branch)")
                if name.startswith("actions/checkout"):
                    uses_checkout = True
            command = step.get("run", "")
            if re.search(r"\becho\b.*\$\{\{\s*secrets\.", command):
                issues.append(f"{where}: a secret is printed with echo")
    if "pull_request_target" in triggers and uses_checkout:
        issues.append("pull_request_target together with a checkout (runs untrusted code with secrets)")
    return sorted(issues)


bad = {
    "on": ["pull_request_target"],
    "jobs": {"t": {"steps": [
        {"uses": "actions/checkout@main"},
        {"uses": "actions/setup-python@v6"},
        {"run": "echo ${{ secrets.TOKEN }}"},
    ]}},
}
for issue in lint_workflow(bad):
    print("-", issue)
print(lint_workflow({"on": "push", "jobs": {}}))
```
```text
- job 't' step 1: actions/checkout@main is not pinned (uses a moving branch)
- job 't' step 3: a secret is printed with echo
- no top-level permissions (the token gets the default rights)
- pull_request_target together with a checkout (runs untrusted code with secrets)
['no top-level permissions (the token gets the default rights)']
```

Four findings, sorted. The first, "no top-level permissions", is a **workflow**-level finding; the others point at a step. (The last line lints a trivial workflow that has no `permissions`: only that one rule fires.) This is a **teaching** linter: it checks four rules on the dictionary and ignores many things, like permissions set per job, or reusable workflows. Problem p006 is this function.

> **Predict the output.** A pull request from a fork changes `ci.yml` so that a step runs `echo ${{ secrets.PYPI_TOKEN }}`. The workflow's event is `pull_request`. What does the log show, and why?

<details><summary>Answer</summary>

The secret is **not available** to a `pull_request` run from a fork, so `${{ secrets.PYPI_TOKEN }}` is **empty**: the step prints an empty line (or nothing useful), not the token. This is the reason for the rule: GitHub never gives secrets to code written by someone with no rights in the repository. If the workflow used `pull_request_target` and checked out the pull request, the secret **would** be exposed, which is why that combination is the classic mistake.

</details>

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw a two-column diagram. Left column: a stranger's fork (a copy of the repository with a modified workflow). Right column: your repository with a safe containing a key labelled SECRET. Show 'pull_request' as an arrow from the fork into a room with no safe and a read-only badge. Then show 'pull_request_target' as an arrow into a room that does contain the safe, with a warning triangle and the text 'safe: only if you never run the fork's code here'. Add a third panel with three lock icons of increasing strength: '@main' (open), '@v5' (padlock that the maintainer can move), '@<commit hash>' (padlock bolted to the wall)."

## 7. Finding mistakes, reading runs and counting minutes

### 7.1 Lint first

This workflow has four mistakes on purpose: a typo in a matrix name, a deprecated command, `=` instead of `==`, and a `needs` that points at a job that does not exist:

```yaml
name: Buggy
on:
  push:
    branches: [main]
jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python: ["3.11", "3.12"]
    steps:
      - uses: actions/checkout@v5
      - uses: actions/setup-python@v6
        with:
          python-version: ${{ matrix.pythn }}
      - run: echo "::set-output name=version::1.0"
      - run: pytest
        if: ${{ failure() && github.ref = 'refs/heads/main' }}
  deploy:
    needs: [tests]
    runs-on: ubuntu-latest
    steps:
      - run: echo "token is ${{ secrets.TOKEN }}"
```

```bash
uvx --from actionlint-py actionlint buggy.yml
```

```text
buggy.yml:15:31: property "pythn" is not defined in object type {python: number} [expression]
   |
15 |           python-version: ${{ matrix.pythn }}
   |                               ^~~~~~~~~~~~
buggy.yml:16:14: workflow command "set-output" was deprecated. use `echo "{name}={value}" >> $GITHUB_OUTPUT` instead: https://docs.github.com/en/actions/using-workflows/workflow-commands-for-github-actions [deprecated-commands]
   |
16 |       - run: echo "::set-output name=version::1.0"
   |              ^~~~
buggy.yml:18:42: got unexpected character ' ' while lexing == operator, expecting '=' [expression]
   |
18 |         if: ${{ failure() && github.ref = 'refs/heads/main' }}
   |                                          ^
buggy.yml:19:3: job "deploy" needs job "tests" which does not exist in this workflow [job-needs]
   |
19 |   deploy:
   |   ^~~~~~~
```

Each message has the **file, line and column**, what is wrong, and the **kind** in brackets (`[expression]`, `[deprecated-commands]`, `[job-needs]`). The first one is the typo of section 3.3, and it also reveals that the matrix value is a `number` (the unquoted `3.12`, section 3.2). The last two stop the workflow from being valid at all. Running `actionlint` before each push turns "push, wait three minutes, read a red cross" into "fix it now". (It also checks the inputs of well-known actions and the `uses:` syntax; it does not check your **policy**, that is section 6.5.)

### 7.2 Reading a failed run

When a run fails on GitHub, work **from the outside in**:

1. **The pull request or commit** shows a red cross next to the check name: that is the workflow and job. Click it.
2. **The run page** lists the jobs as a graph (the `needs` of section 4) and the matrix jobs as separate entries. Find the **first red** job: a skipped (grey) job is only a victim.
3. **The job page** lists the steps; each is a collapsed log. Open the first step marked failed. The **last lines** of that step usually hold the real error (a test failure, a lint message, a command not found). The commands you wrote in `run:` are printed first, so you can copy them.
4. **Reproduce it locally** with the same command on the same Python version. A failure that happens only on one matrix cell (say Windows, Python 3.13) is a real compatibility finding: a path separator, an encoding, a missing feature of that version.
5. Fix, push, and look at the new run. (A **re-run** button repeats a run without a new commit; use it only for failures you believe come from the network or the runner, not from your code.)

This chapter has no real log to show you, because we do not run workflows from here. Your first red run, in lab problem p011, is where you will read one.

| What you see | A likely cause |
|---|---|
| Step 1 (checkout) works, `uv sync` finds no project | the checkout is missing, or the project is in a subfolder (`working-directory:`) |
| `uv sync --locked` fails | `uv.lock` is out of date with `pyproject.toml`: run `uv lock` locally and commit it |
| Only one matrix cell is red | a version-specific or OS-specific bug in the code or in a dependency |
| Tests pass locally, fail in CI | something local that CI lacks: a file you did not commit, an environment variable, a network service, a timezone, a Python version |
| "Resource not accessible by integration" or a permission message | the token's `permissions` is too small for what the step does |
| A job is skipped and you expected it to run | a `needs` job failed, or its `if:` is false (sections 4.4 and 5.1) |
| A run did not start | the event or branch filter does not match (section 1.3), or the YAML is invalid |

### 7.3 Counting minutes

Hosted runners are **free within a monthly allowance** for private repositories and free for public ones, and measured in **minutes** beyond that (the exact allowances and prices belong to GitHub's billing page and change). Two rules matter for design, and both are in the pricing documentation:

- Each job's time is **rounded up** to a whole minute: a job that takes 61 seconds counts as 2 minutes, and a job of 1 second counts as 1.
- Runners have **multipliers**: a minute on Windows or macOS counts as **more than one** billed minute than a Linux minute.

A model of the arithmetic, **with example multipliers for practice only** (Linux 1, Windows 2: look up the current values before you plan a budget):

```python run
import math


def billed_minutes(jobs, multipliers):
    """jobs: [(runner, seconds)]. Each job is rounded UP to whole minutes, then multiplied."""
    total = 0
    for runner, seconds in jobs:
        total += math.ceil(seconds / 60) * multipliers[runner]
    return total


multipliers = {"linux": 1, "windows": 2}            # example numbers for practice only
print(billed_minutes([("linux", 61), ("linux", 59), ("windows", 61)], multipliers))
print(billed_minutes([("linux", 0)], multipliers))
```
```text
7
0
```

61 seconds on Linux is 2 minutes, 59 seconds is 1, and 61 seconds on Windows is 2 × 2 = 4: 2 + 1 + 4 = **7**. Practical consequences: **many tiny jobs cost more than one job with several steps** (each is rounded up, and each pays the setup again), a **big matrix multiplies** the cost, and `cancel-in-progress` and `fail-fast` save minutes. Problem p010 is this function. Lab problem p012 asks you to measure **your own** durations; this chapter gives none.

> **Try it.** Your project has 3 Python versions on Linux and 3 on Windows, and the tests take 70 seconds per job. With the example multipliers (Linux 1, Windows 2), what does one run cost in billed minutes? And how many if you test Windows with only the newest Python?

<details><summary>Answer</summary>

Each job is rounded up: 70 seconds is **2 minutes**. Linux: 3 jobs × 2 × 1 = 6. Windows: 3 jobs × 2 × 2 = 12. Total **18**. With Windows on the newest Python only: 6 + 1 × 2 × 2 = 6 + 4 = **10**. (A realistic trade: test every version on the cheap runner, and the edges on the expensive ones. Use `include` and `exclude`, section 3.)

</details>

## 8. Common traps

### 8.1 Unquoted versions in a matrix

`python: [3.9, 3.10]` tests Python 3.1. Quote every version (section 3.2).

### 8.2 Forgetting the checkout, or `permissions`

No checkout means no code (section 2.4). No `permissions` means the **default** token rights, which can be broad. Write `permissions: contents: read` at the top of every workflow.

### 8.3 Unpinned actions

`@main` and `@master` change under you; a tag can be moved; a commit hash cannot (section 6.4).

### 8.4 `pull_request_target` with a checkout

It runs a stranger's code with your secrets (section 6.3). Use `pull_request` for tests.

### 8.5 Secrets in logs

Masking is not a safeguard. Do not echo secrets, and give a secret only to the step that needs it.

### 8.6 Expecting files between jobs

Each job starts on an empty runner. Upload and download an **artifact** or use a cache (section 5.2).

### 8.7 A `!` or a colon at the start of a YAML value

`if: !cancelled()` is a YAML error (section 5.1). Quote the expression.

### 8.8 `on:` read as `True`

If your own code reads workflows with PyYAML, the key `on` is `True`. Use `wf.get("on", wf.get(True))`.

### 8.9 Testing a condition only on the happy path

An `if:` that is never true silently skips a step. Try each condition on a throwaway branch with both a passing and a failing run, and read the skipped steps.

### 8.10 Workflows that "work" only because of the matrix cell you looked at

Look at **all** cells (`fail-fast: false`): a red Windows cell next to a green Linux one is a real bug.

### 8.11 Cancelling a release

`cancel-in-progress` on a deployment workflow can stop it halfway. Use it for CI checks only.

### 8.12 A cache that is wrong

A key without the lock-file hash serves stale packages; a key with a timestamp never hits (section 4.2).

## 9. Project: a workflow generator and linter

**Goal.** Put the chapter together in one function that **builds** a workflow dictionary from a small spec (Python versions, operating systems, commands), following the rules: least-privilege permissions, pinned versions, a matrix and the cache. Then check the result with the linter of section 6.5 and expand its matrix with the function of section 3.

### 9.1 The generator

```python run
def make_workflow(spec):
    """Build a least-privilege CI workflow dict from a small spec."""
    matrix = {"python": spec["python"]}
    runs_on = spec.get("os", ["ubuntu-latest"])
    if len(runs_on) > 1:
        matrix = {"os": runs_on, "python": spec["python"]}
    steps = [
        {"uses": "actions/checkout@v5"},
        {"uses": "astral-sh/setup-uv@v6",
         "with": {"enable-cache": True, "python-version": "${{ matrix.python }}"}},
        {"run": "uv sync --locked"},
    ]
    steps += [{"run": command} for command in spec.get("commands", ["uv run pytest -q"])]
    return {
        "name": spec.get("name", "CI"),
        "on": {"push": {"branches": spec.get("branches", ["main"])}, "pull_request": None},
        "permissions": {"contents": "read"},
        "jobs": {"test": {
            "name": "Python ${{ matrix.python }}" + (" on ${{ matrix.os }}" if len(runs_on) > 1 else ""),
            "runs-on": "${{ matrix.os }}" if len(runs_on) > 1 else runs_on[0],
            "strategy": {"fail-fast": False, "matrix": matrix},
            "steps": steps,
        }},
    }


workflow = make_workflow({"python": ["3.11", "3.13"], "os": ["ubuntu-latest", "windows-latest"],
                          "commands": ["uv run ruff check", "uv run pytest -q"]})
print(lint_workflow(workflow))
combos = expand_matrix(workflow["jobs"]["test"]["strategy"]["matrix"])
print(len(combos), "jobs:", [(c["os"][:3], c["python"]) for c in combos])
print(yaml.safe_dump(workflow, sort_keys=False))
```
```text
[]
4 jobs: [('ubu', '3.11'), ('ubu', '3.13'), ('win', '3.11'), ('win', '3.13')]
name: CI
'on':
  push:
    branches:
    - main
  pull_request: null
permissions:
  contents: read
jobs:
  test:
    name: Python ${{ matrix.python }} on ${{ matrix.os }}
    runs-on: ${{ matrix.os }}
    strategy:
      fail-fast: false
      matrix:
        os:
        - ubuntu-latest
        - windows-latest
        python:
        - '3.11'
        - '3.13'
    steps:
    - uses: actions/checkout@v5
    - uses: astral-sh/setup-uv@v6
      with:
        enable-cache: true
        python-version: ${{ matrix.python }}
    - run: uv sync --locked
    - run: uv run ruff check
    - run: uv run pytest -q
```

The linter finds nothing (the generator follows its rules), the matrix gives 4 jobs, and `yaml.safe_dump` turns the dictionary back into the YAML text (with `sort_keys=False` to keep our order; the key `on` is written as `'on'` because PyYAML quotes the words it would otherwise read as booleans). One more step makes the point of the chapter: we saved that exact text to a file and ran the **real** `actionlint` on it:

```bash
uvx --from actionlint-py actionlint generated.yml
```

```text
(no output; exit code 0)
```

The generated workflow is valid for the real linter too. (It is the YAML of the output above; the actual file was identical.) A workflow generator is a normal way to keep **many** repositories consistent: one function, one policy.

### 9.2 What a generator should refuse

A generator must be as strict as the linter. Three examples of a spec that **should not** produce a workflow:

- an empty list of Python versions (an empty matrix makes no jobs, and GitHub rejects it);
- a version that is not a string (`3.10` as a number is `3.1`, section 3.2);
- a command that prints a secret.

Problem p013 asks you to write `make_workflow` with tests that run the linter on the result, expand the matrix, and check `permissions: contents: read` and the pinned actions.

> **Try it.** Add a parameter `cache: False` to `make_workflow` that leaves out `enable-cache`. Which part of the dictionary changes, and does the linter need a new rule?

<details><summary>Answer</summary>

Only the `with` dictionary of the `setup-uv` step changes: it keeps `python-version` and drops `enable-cache` (build it with an `if spec.get("cache", True)`). The linter does not need a new rule: a missing cache is slower, not unsafe, and a **policy** linter is about safety. (A style linter could suggest it; keep the two kinds of rules apart.)

</details>

## Summary

- **CI** runs your checks on a clean machine on every push and pull request. In GitHub Actions: an **event** starts a **workflow** (a YAML file in `.github/workflows/`), which has **jobs** that run in parallel on fresh **runners**, each with ordered **steps** (`run:` commands or `uses:` actions).
- A workflow file **is data**: YAML becomes a dictionary. PyYAML reads the key `on` as `True`; unquoted `3.10` becomes `3.1`; `yes` becomes `True`. Quote versions.
- A first CI for a uv project: `permissions: contents: read`, `actions/checkout`, `astral-sh/setup-uv`, then `uv sync --locked`, `uv run ruff check`, `uv run ruff format --check`, `uv run pytest`. The commands are the ones you run locally.
- **Run `actionlint`** (`uvx --from actionlint-py actionlint file.yml`) before every push: it catches typos in `${{ }}` names, deprecated commands, bad operators and unknown `needs`.
- A **matrix** makes one job per combination of its axes; `exclude` removes matching combinations; `include` adds keys to matching ones or makes a new one; `fail-fast: false` lets all finish. `${{ matrix.x }}` is replaced in each job.
- **Caches** are keyed by a fingerprint: OS, Python, **hash of the lock file**. Commit `uv.lock` and use `--locked`.
- **`needs`** orders jobs into levels; a job whose needed job did not succeed is **skipped**, unless it has `if: always()`. A step without `if:` runs only on `success()`.
- `if:` uses contexts, single-quoted strings, `==`, `!=`, `&&`, `||`, `!` and `success()`, `failure()`, `always()`, `cancelled()`. Quote a value that starts with `!`. Values leave a job through `outputs`; files leave through **artifacts**.
- **Secrets** are masked, not safe: give them only to the step that needs them. **Fork pull requests** get no secrets and a read-only token, because they run untrusted code. **`pull_request_target`** runs trusted workflow code with secrets: never check out and run the pull request's code in it.
- Use **least-privilege `permissions`**, and **pin actions** (never `@main`; a commit hash is safest). Trusted publishing (`id-token: write`, an `environment`) avoids stored tokens.
- Billing rounds **each job up** to a whole minute and multiplies by the runner's multiplier: fewer, bigger jobs and smaller matrices cost less. Numbers come from GitHub's pricing page and your own runs.
- Reading a failed run: first red job, first failed step, last lines, reproduce locally.

## Checklist

Tick each one only when you can do it **without looking**.

- [ ] I can name the event, workflow, job, step and runner in a workflow file, and say which of them run in parallel.
- [ ] I can write a CI workflow for a uv project with Ruff and pytest, and run `actionlint` on it.
- [ ] I can say how many jobs a matrix with `include` and `exclude` produces.
- [ ] I can explain why `3.10` must be quoted, and why `on` becomes `True` in PyYAML.
- [ ] I can say what a good cache key contains and why the lock file belongs in it.
- [ ] I can order jobs by `needs`, and say what happens to the later jobs when one fails.
- [ ] I can evaluate a simple `if:` expression and name the status functions.
- [ ] I can pass a value between jobs with outputs, and a file with an artifact.
- [ ] I can explain why a fork pull request has no secrets, and why `pull_request_target` plus a checkout is dangerous.
- [ ] I can write least-privilege `permissions` and pin an action.
- [ ] I can read a failed run from the outside in.
- [ ] I can compute billed minutes with rounding and multipliers.

## Further reading

- The GitHub Actions documentation (docs.github.com/actions): "Workflow syntax", "Events that trigger workflows", "Contexts" and "Expressions", "Security hardening for GitHub Actions" (secrets, permissions, `pull_request_target`, pinning), and the billing pages. Names, defaults and prices change, so read the current page.
- The `actionlint` documentation (github.com/rhysd/actionlint): the list of checks.
- The READMEs of `astral-sh/setup-uv` and `actions/setup-python` for the inputs of each action, and the uv documentation page "Using uv in GitHub Actions".
- swe.01 section 10 (GitHub flow and a first workflow), core.25 (uv), core.26 (the same checks before a commit), core.27 section 10 (pull requests and clean history) and core.28 (builds, tags and trusted publishing).
