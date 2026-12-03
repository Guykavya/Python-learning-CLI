# Chapter 25: Working with uv

In chapter 13 you learned the **standard tools**: `venv` makes an isolated environment, `pip` installs packages into it, `pip freeze` writes the versions down, and `pyproject.toml` describes a project. Everything in that chapter still works, on every machine that has Python.

This chapter shows a **newer tool that does all of those jobs together**: **uv**. You will not learn new ideas. You will learn how the ideas you already know (virtual environment, dependency, lock file, Python version) are handled by one command-line program, so that you can start a project, share it, and rebuild it on another computer without thinking about the plumbing.

By the end of this chapter you reach the three outcomes of the module:

- You can **create, run and lock** a project with uv from an empty folder.
- You can **read `pyproject.toml` and `uv.lock`** and say what each one is for.
- You can **translate a pip workflow into uv commands and back**.

Along the way you will answer these questions:

- What does `pip` give you, and what does it leave to you?
- What are `pyproject.toml`, `.python-version`, `uv.lock` and `.venv`, and which of them go into git?
- What is the difference between `uv add requests` and `uv pip install requests`?
- Why do you never type `source .venv/bin/activate` with uv?
- What is the difference between `uv sync --locked` and `uv sync --frozen`?
- How do you run a command-line tool such as `ruff` without installing it into your project?
- When is plain `pip` still the right tool?

## How to use this chapter

- Keep a terminal open and **type the commands yourself** in an empty practice folder (not inside another project).
- When you see a **Predict the output** or **Try it** box, decide your answer first. Only then open the hidden answer.
- Lines of a `bash` block are commands you type. The `text` block under it is what the tool printed.
- **Every output in this chapter was captured by really running uv 0.13.12 on Linux (Ubuntu) with Python 3.14.** The test machine had network access. Machine-specific values are marked: **paths** (shown as `/home/you/lab/...`; yours differ), **package versions** (PyPI changes every day: you will get newer versions of `requests` and friends), **timings**, and **hashes**.
- uv is young and changes. Your version may print slightly different words, or choose different defaults for `uv init`. The ideas stay the same. Run `uv --version` and `uv help <command>` to see what yours does.
- Older chapters are linked, not repeated: virtual environments and pip are in chapter 13 (sections 12 to 14), installing Python versions is in chapter 1 (section 3).

The chapter is shorter than the big ones on purpose. The topic is narrow: one tool, used every day. Read it with a terminal open and it is an afternoon, not a week.

## Table of contents

1. [Why uv](#1-why-uv)
2. [Installing uv and checking it](#2-installing-uv-and-checking-it)
3. [Python versions with `uv python`](#3-python-versions-with-uv-python)
4. [Starting a project: `uv init`](#4-starting-a-project-uv-init)
5. [Dependencies: `uv add` and `uv remove`](#5-dependencies-uv-add-and-uv-remove)
6. [Running code: `uv run` and the managed `.venv`](#6-running-code-uv-run-and-the-managed-venv)
7. [Locking and syncing](#7-locking-and-syncing)
8. [Tools without a project: `uvx` and `uv tool`](#8-tools-without-a-project-uvx-and-uv-tool)
9. [From pip to uv](#9-from-pip-to-uv)
10. [Common traps](#10-common-traps)
11. [Project: convert a requirements.txt project into a locked uv project](#11-project-convert-a-requirementstxt-project-into-a-locked-uv-project)
12. [Summary](#summary)

## 1. Why uv

### 1.1 What pip gives you, and what it does not

Let us be fair to `pip`. It ships with Python, it is on every machine, and it does one job well: **install a package (and the packages it needs) into an environment**. For one-off installs it is perfect.

A real project needs more than that. Compare what you must do **by hand** with pip, with what you get with a project manager:

| Job | With `venv` + `pip` | With uv |
|---|---|---|
| Which Python version? | install it yourself, remember it | `.python-version`, uv fetches it |
| Make the environment | `python -m venv .venv` | automatic |
| Use the environment | `source .venv/bin/activate` | `uv run ...` |
| Install a library | `pip install requests` | `uv add requests` |
| Record the dependency | edit `pyproject.toml` by hand | done by `uv add` |
| Pin exact versions | `pip freeze > requirements.txt` | `uv.lock`, automatic |
| Rebuild on another machine | `pip install -r requirements.txt` | `uv sync` |

Look at the line "Record the dependency". With pip, **installing** and **recording** are two separate actions, and it is easy to do one and forget the other. You `pip install requests`, the program works on your machine, and a week later it fails on a teammate's machine because `requests` was never written into a file. uv joins the two: the same command installs and records.

And look at "Pin exact versions". `requests>=2.31` in `pyproject.toml` allows many versions. A **lock file** says exactly which ones you tested. You met this idea in chapter 13, section 14. uv makes the lock file a normal, automatic part of every command.

### 1.2 What uv is

**uv** is a program written in Rust by the company Astral. It is **not part of Python**; you install it once. It reads and writes the **standard** files (`pyproject.toml`, wheels, PyPI), so nothing you learn is locked inside uv. It also writes one file of its own, `uv.lock`.

It is also **fast**. Most of the speed comes from a shared cache (a package downloaded once is reused by every project) and from doing the work in parallel. You will notice it as "the command finished before I looked away". Section 5 shows a real timing from the test machine.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw two horizontal pipelines side by side. Top one, 'pip way': six boxes in a row joined by arrows: 'install Python', 'python -m venv .venv', 'source .venv/bin/activate', 'pip install requests', 'edit pyproject.toml by hand', 'pip freeze > requirements.txt'. Mark the last two boxes in red with the note 'easy to forget'. Bottom one, 'uv way': two boxes, 'uv add requests' and 'uv run main.py', with one big arrow under them labelled 'Python version, .venv, pyproject.toml and uv.lock all handled'."

### 1.3 When pip is still right

Use plain `pip` (inside a venv) when:

- you are on a machine where you cannot install extra programs and just need one library;
- you follow a tutorial or a server setup that says `pip install -r requirements.txt`;
- you are **learning how environments work** (that is why chapter 13 teaches it first).

Use uv for **projects you will share, rerun, or come back to in six months**. The two are friends: uv can even run pip-style commands (section 9). Your skills from chapter 13 carry over, because uv uses the same virtual environments, the same PyPI, the same `pyproject.toml`.

## 2. Installing uv and checking it

### 2.1 Ways to install

There is more than one official way. They all put one program, `uv` (and `uvx`), on your `PATH`:

| Way | Command | Note |
|---|---|---|
| Official installer script | see the uv documentation for the current line | downloads and runs a script from Astral |
| With pip or pipx | `pipx install uv` or `pip install uv` | good if you already trust pip |
| Homebrew (macOS, Linux) | `brew install uv` | updated through brew |
| Linux distribution packages | `apt`, `dnf`, `pacman` ... | some distributions package it; check the version |
| Windows | the installer script for PowerShell, or `winget install --id=astral-sh.uv` | see the documentation |

**Read the script before you run it.** Installers that you pipe from the internet into a shell run with your permissions. That is a normal practice for many tools, but a good habit is: open the URL in a browser, read what the script does (it is short), and only then run it. If a package manager you already trust has uv, that is a fine route too.

The uv documentation (see Further reading) always has the current commands. We do not copy them here because they change.

### 2.2 Check that it works

```bash
uv --version
```

```text
uv 0.13.12 (x86_64-unknown-linux-gnu)
```

(Machine-specific: the version and the platform name. Yours may be newer.)

If the shell says `uv: command not found`, the folder that holds the program is not on your `PATH`. Chapter 1, section 2 explained `PATH`. The installer prints which folder it used (on Linux often `~/.local/bin`); add it to `PATH` in your shell profile and open a new terminal.

You can update uv later with the same route you installed it by (for example `pipx upgrade uv`). If you used the standalone installer, `uv self update` does it.

> **Try it.** Run `uv --version` and `uv help`. Find the commands `init`, `add`, `run`, `sync`, `lock`, `python`, `tool` in the list. Which one do you think starts a new project?

<details><summary>Answer</summary>

`uv init` starts a new project. The others you will use in this chapter: `add` (add a dependency), `run` (run a command in the project's environment), `sync` (make the environment match the lock file), `lock` (write the lock file), `python` (manage Python versions), `tool` (command-line tools).

</details>

## 3. Python versions with `uv python`

Chapter 1, section 3 explained why a project should say which Python it needs, and showed the manual routes (system package, pyenv). uv has its own: it can **list, download and pin** Python versions. Read the chapter 1 section first if the idea is new.

### 3.1 See what is available

```bash
uv python list
```

On the test machine the list was long (every version uv could download, plus the ones found on disk). A trimmed excerpt:

```text
cpython-3.15.2-linux-x86_64-gnu                   <download available>
cpython-3.14.10-linux-x86_64-gnu                  <download available>
cpython-3.14.4-linux-x86_64-gnu                   /usr/bin/python3.14
cpython-3.14.4-linux-x86_64-gnu                   /usr/bin/python3 -> python3.14
cpython-3.13.18-linux-x86_64-gnu                  <download available>
cpython-3.12.16-linux-x86_64-gnu                  <download available>
cpython-3.11.18-linux-x86_64-gnu                  <download available>
```

(Machine-specific: the exact versions and the paths. The rule you can rely on: a line with a **path** is a Python already on your machine; a line with `<download available>` is one uv can fetch.)

Two commands do the rest. They are shown here, **not run** (a download would change the test machine):

```bash
uv python install 3.12      # download Python 3.12 into uv's own folder
uv python pin 3.12          # write 3.12 into the file .python-version
```

`uv python install` does not touch your system Python. The downloaded Python lives in a folder owned by uv, so you can delete it without breaking anything else.

### 3.2 Pinning: the `.python-version` file

`uv python pin 3.14` on the test machine printed:

```text
Pinned `.python-version` to `3.14`
```

That file is one line of text. uv reads it whenever it creates or checks a `.venv`. If the pinned Python is not on the machine, uv downloads it. A teammate (or you in a year) gets the same major version automatically.

Do not confuse the two version settings of a project; they answer different questions:

| Setting | Where | Question it answers |
|---|---|---|
| `requires-python = ">=3.11"` | `pyproject.toml` | which Pythons **may** run this code (the promise) |
| `3.14` | `.python-version` | which Python **I use** while developing (the choice) |

The choice must fit inside the promise. A library usually promises a wide range (`>=3.11`) and develops on one version.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw a number line of Python versions 3.9, 3.10, 3.11, 3.12, 3.13, 3.14. Shade everything from 3.11 to the right and label the shaded band 'requires-python = >=3.11 (pyproject.toml: allowed)'. Put one arrow pointing at 3.14 labelled '.python-version = 3.14 (the one I develop with)'. Add a red X on 3.10 with the note 'refused: too old'."

## 4. Starting a project: `uv init`

### 4.1 What `uv init` creates

In an empty practice folder:

```bash
uv init --no-package hello-uv
cd hello-uv
ls -a
```

```text
Initialized project `hello-uv` at `/home/you/lab/hello-uv`
.
..
.git
.gitignore
.python-version
README.md
main.py
pyproject.toml
```

(Machine-specific: the path.) Notice what uv gave you in one command: a git repository (`.git`), a `.gitignore`, the Python pin, an empty README, a first script and the project file.

The flag `--no-package` matters. In uv 0.13 the **default** for `uv init` is a *packaged* project: a `src/hello_uv/__init__.py` folder, a `[build-system]` table and a `[project.scripts]` entry, so that your project is installable and gets its own command. That is the right shape for a library or a command-line app (you will build one in the capstone). For a script-like project, a single folder with a `main.py`, `--no-package` is simpler, and that is what we use in this chapter. The words "default" and "flag names" are the kind of detail that changes between uv versions, so check `uv init --help`.

> **Try it.** Run `uv init --bare practice` in another empty place and look at the folder. How is it different from the output above?

<details><summary>Answer</summary>

`--bare` creates **only** `pyproject.toml`: no `main.py`, no README, no `.python-version`, no git repository. It is what you use to bring uv into a folder that already has code. On the test machine, `uv init --bare tiny` produced a folder with exactly one file, and its `pyproject.toml` was:

```text
[project]
name = "tiny"
version = "0.1.0"
requires-python = ">=3.14"
dependencies = []
```

</details>

### 4.2 `pyproject.toml`, line by line

```bash
cat pyproject.toml
```

```text
[project]
name = "hello-uv"
version = "0.1.0"
description = "Add your description here"
readme = "README.md"
requires-python = ">=3.14"
dependencies = []
```

(Machine-specific: `requires-python`. uv wrote the version of the Python it found, 3.14. If you will share the project, **lower it** to the oldest version you really support, for example `">=3.11"`.)

| Line | Meaning |
|---|---|
| `name` | the project name; also the name other projects would use to depend on it |
| `version` | your own version number |
| `description`, `readme` | text shown on package index pages; edit freely |
| `requires-python` | the promise from section 3.2 |
| `dependencies` | the packages your project needs **to run**; empty for now |

Chapter 13, section 15 explains the whole file and its `[build-system]` part. For uv projects you mostly touch two lines: `requires-python` and `dependencies`, and for `dependencies` you will let `uv add` do it.

If you did `uv init` inside a folder with git configured, uv may also add an `authors` line from your git name and e-mail. Remove it before publishing a project if you do not want your e-mail inside.

### 4.3 Reading TOML from Python

`pyproject.toml` is **TOML**, a simple text format. Python 3.11 added the module `tomllib` to read it. You will use it in the problems of this module, so here is the whole idea in a few lines. Two details: you open the file in **binary** mode (`"rb"`), and you get plain dicts and lists back.

```python
import tomllib

with open("pyproject.toml", "rb") as f:
    data = tomllib.load(f)
print(data["project"]["name"])
print(data["project"]["dependencies"])
print(tomllib.loads('name = "x"\n[a]\nb = [1, 2]\n'))
```

Run in the `hello-uv` folder after section 5 (when `requests` is in the dependencies), this printed:

```text
hello-uv
['requests>=2.31,<3']
{'name': 'x', 'a': {'b': [1, 2]}}
```

`tomllib.load(file)` reads from a binary file. `tomllib.loads(text)` reads from a **string**, which is handy in tests. A table such as `[a]` becomes a nested dict. There is no `tomllib.dump`: the standard library only **reads** TOML.

(If you run the block above in a folder with no `pyproject.toml`, you get a `FileNotFoundError`. That is the point of the folder instructions.)

### 4.4 `.python-version`, `main.py`, `.gitignore`

```bash
cat .python-version
cat .gitignore
```

```text
3.14
# Python-generated files
__pycache__/
*.py[oc]
build/
dist/
wheels/
*.egg-info

# Virtual environments
.venv
```

The `.gitignore` already lists `.venv`. That is not an accident: the environment is **rebuildable** and large, so it never goes into git (section 10 comes back to this). What **does** go into git: `pyproject.toml`, `.python-version`, `uv.lock` (next sections), your code, and the README.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw a folder tree called hello-uv/ with these entries: .git, .gitignore, .python-version (content '3.14'), README.md, main.py, pyproject.toml, uv.lock, .venv. Colour pyproject.toml, .python-version, uv.lock, main.py and README.md green with the label 'commit to git', and colour .venv grey with a crossed-out git icon and the label 'rebuildable: never commit'. Draw an arrow from pyproject.toml and uv.lock into .venv labelled 'uv sync builds it'."

## 5. Dependencies: `uv add` and `uv remove`

### 5.1 First run: the environment appears by itself

You did not create a virtual environment. Yet running the script works:

```bash
uv run main.py
ls -a
```

```text
Using CPython 3.14.4 interpreter at: /usr/bin/python3.14
Creating virtual environment at: .venv
Hello from hello-uv!
.
..
.git
.gitignore
.python-version
.venv
README.md
main.py
pyproject.toml
uv.lock
```

(Machine-specific: the interpreter path and the exact Python 3.14.x.) Two things happened. uv found a Python that fits `.python-version` and `requires-python`, and created **`.venv`** with it. It also wrote **`uv.lock`**, even though the project has no dependencies yet. We look inside the lock file in section 7.

### 5.2 `uv add`

```bash
uv add requests
```

```text
Resolved 6 packages in 10ms
Installed 5 packages in 6ms
 + certifi==2026.11.20
 + charset-normalizer==3.5.3
 + idna==3.20
 + requests==2.34.2
 + urllib3==2.8.0
```

(Machine-specific: versions and timings. This output was captured on 2026-12-03; today PyPI has newer versions.)

Read it like a story. **Resolved 6 packages**: uv worked out the whole dependency tree: `requests` needs four other packages (`certifi`, `charset-normalizer`, `idna`, `urllib3`), plus your own project, which counts as the sixth. **Installed 5 packages**: it put the five libraries into `.venv`. The lines with `+` are what was added.

Now the file you did not edit:

```bash
cat pyproject.toml
```

```text
[project]
name = "hello-uv"
version = "0.1.0"
description = "Add your description here"
readme = "README.md"
requires-python = ">=3.14"
dependencies = [
    "requests>=2.34.2",
]
```

uv wrote `"requests>=2.34.2"` itself: "at least the version I just installed". That is a **lower bound**, a statement of what your code needs. It is **not** the exact pin. The exact pins are in `uv.lock`.

You may write the range yourself. A quoted spec lets you keep an upper bound, which is wise for libraries that break their users:

```bash
uv add "requests>=2.31,<3"
```

(Quote the spec: without quotes the shell treats `<` and `>` as redirection, and you would create a file named `3`.)

**Why `>=` and not `==`?** Think of two roles. `pyproject.toml` says what your code **accepts** (a range, easy to combine with other projects' ranges). `uv.lock` says what you **actually use** (one exact version of everything). A range in one file plus an exact list in the other gives you both freedom and repeatability. This split is the main idea of the chapter; section 7 returns to it.

### 5.3 Dependency groups: development-only packages

Your tests need `pytest`, but a user of your program does not. Put such packages into a **group**:

```bash
uv add --dev pytest
tail -5 pyproject.toml
```

```text
Resolved 12 packages in 13ms
Installed 5 packages in 28ms
 + iniconfig==2.3.1
 + packaging==26.4
 + pluggy==1.7.0
 + pygments==2.21.0
 + pytest==9.2.0
[dependency-groups]
dev = [
    "pytest>=9.2.0",
]
```

(Output of the two commands joined; versions are machine-specific.) The new table is called `[dependency-groups]`. It is a standard (PEP 735), not a uv invention. `dev` is the group uv installs by default when you work on the project, and leaves out when someone installs your project as a library.

See the whole tree with `uv tree`:

```bash
uv tree
```

```text
Resolved 12 packages in 2ms
hello-uv v0.1.0
├── requests v2.34.2
│   ├── certifi v2026.11.20
│   ├── charset-normalizer v3.5.3
│   ├── idna v3.20
│   └── urllib3 v2.8.0
└── pytest v9.2.0 (group: dev)
    ├── iniconfig v2.3.1
    ├── packaging v26.4
    ├── pluggy v1.7.0
    └── pygments v2.21.0
```

A tree like this answers "why is this package here?". `idna` is installed because `requests` needs it, and you never asked for it directly. Those are **transitive** dependencies.

### 5.4 `uv remove`

```bash
uv remove requests
```

```text
Resolved 7 packages in 4ms
Uninstalled 5 packages in 4ms
 - certifi==2026.11.20
 - charset-normalizer==3.5.3
 - idna==3.20
 - requests==2.34.2
 - urllib3==2.8.0
```

Not only `requests` went away: the four packages that were there **only because of it** went with it. `pip uninstall requests` would have left them behind (it removes just what you name). That is a real difference: the environment stays an exact reflection of what the project needs. `pyproject.toml` and `uv.lock` were updated too.

> **Predict the output.** You run `uv add requests` and then `uv add "requests>=2.31,<3"` in the same project. How many `requests` lines does `dependencies` have afterwards, and which one?

<details><summary>Answer</summary>

One. uv **replaces** the entry for the same package name instead of adding a second one, so only `"requests>=2.31,<3"` remains. The same rule is what problem p004 of this module asks you to implement.

</details>

### 5.5 When no version fits

Sometimes you ask for something that cannot exist. Here the project asks for `requests` version 99 or newer:

```bash
uv add "requests>=99"
echo "exit code: $?"
```

```text
error: Failed to add dependencies
  cause: No solution found when resolving dependencies
  cause: Because only requests<=2.34.2 is available and your project depends on requests>=99, we can conclude that your project's requirements are unsatisfiable.

hint: If you want to add the package regardless of the failed resolution, provide the `--frozen` flag to skip locking and syncing
exit code: 1
```

(Machine-specific: the newest `requests` version.) Learn to read this kind of message from the bottom of the middle line: it names **the newest version that exists** (`requests<=2.34.2`), **what you asked for** (`requests>=99`) and the conclusion ("unsatisfiable"). Nothing was changed: `pyproject.toml` and `uv.lock` are exactly as before, because uv writes them only after a successful resolve.

Real conflicts are often between two **different** libraries that need incompatible versions of a third one. The message then usually names all three, and the fix is to loosen one range, upgrade one of the two libraries, or drop one. Do not follow the hint about `--frozen` unless you understand it (section 7.4): it would write the bad requirement without checking it.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw a dependency tree for hello-uv as boxes and arrows. Root box 'hello-uv'. Two children: 'requests >=2.31,<3' and 'pytest (group: dev)'. Under requests, four boxes: certifi, charset-normalizer, idna, urllib3. Under pytest, four boxes: iniconfig, packaging, pluggy, pygments. Then show 'uv remove requests' as a red cross over the requests box and its four children, with the pytest side untouched."

## 6. Running code: `uv run` and the managed `.venv`

### 6.1 Why you never activate

In chapter 13 you activated the environment (`source .venv/bin/activate`) so that the word `python` in your shell meant the environment's Python. What `activate` really does (chapter 1, section 6, "what a venv really is") is change `PATH` for **that terminal window**. Its weak points are human ones: you forget to activate, you activate the wrong environment, you leave it active when you change folders.

`uv run` removes the step. It does three things each time you call it:

1. find the project (the folder with `pyproject.toml`, looking upward);
2. make sure `.venv` exists and **matches the lock file** (creating or updating it if not);
3. run your command with that environment's Python first.

```bash
uv run python -c "import sys, requests; print(sys.prefix); print(requests.__version__)"
uv run which python
```

```text
/home/you/lab/hello-uv/.venv
2.34.2
/home/you/lab/hello-uv/.venv/bin/python
```

(Machine-specific: the path and the version.) `sys.prefix` is the `.venv` folder, so the code ran inside the project environment. The terminal itself was never changed: type `which python` without `uv run` and you still get your normal Python. That is the point. The environment applies **only to the command you gave to `uv run`**.

Everything you used to type after `python` works after `uv run`:

```bash
uv run main.py
uv run python -m http.server
uv run pytest
uv run python
```

The last line opens a REPL (chapter 1) with the project's libraries importable.

### 6.2 `uv run` also keeps things in sync

You can add a library by editing `pyproject.toml` by hand, and the next `uv run` notices:

```bash
uv run python -c "import rich"
```

On the test machine, after we typed `"rich"` into `dependencies` by hand, uv updated the lock file and installed three new packages before running the command, and the import worked. So `uv run` is **safe by default**: it never runs your code against a stale environment. The price is that `uv run` may change `uv.lock` for you. If that surprises you (in a script or CI), use the stricter flags of section 7.

### 6.3 Using the environment from an editor

Editors do not know about `uv run`. Point them at the interpreter inside `.venv` (VS Code: "Python: Select Interpreter", chapter 1 section 5 shows the steps). The path is `.venv/bin/python` on Linux and macOS, `.venv\Scripts\python.exe` on Windows.

Should you still be able to activate it? Yes: `.venv` is a completely ordinary virtual environment. `source .venv/bin/activate` works and is sometimes convenient (a long interactive session). It is just not **needed**.

### 6.4 One-file scripts with their own dependencies

Not everything is a project. Sometimes you write one script, `fetch.py`, and want to hand it to a friend as a **single file** that still knows which libraries it needs. Python has a standard for this (PEP 723): a specially formatted comment block at the top of the file. uv writes and reads it:

```bash
uv init --script fetch.py --python 3.11
uv add --script fetch.py rich
head -6 fetch.py
```

```text
Initialized script at `fetch.py`
Resolved 4 packages in 133ms
# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "rich>=15.0.0",
# ]
# ///
```

(Output of the three commands joined. Machine-specific: the version. The first run also downloaded Python 3.11 into uv's own folder, because the test machine only had 3.14 and the script asked for 3.11 or newer; that download printed a progress line, left out here.) The block between `# /// script` and `# ///` is ordinary comments to Python, but uv reads it as TOML. Replace the body of the script with something that uses the library and run it:

```python
from rich import print

print("[bold green]hello from a script with its own dependencies[/]")
```

```bash
uv run fetch.py
ls -a
```

```text
Installed 4 packages in 75ms
hello from a script with its own dependencies
.
..
fetch.py
```

The folder holds **one file**. No `pyproject.toml`, no `.venv`, no `uv.lock` beside it. uv built a throw-away environment from the comment block, cached it, and ran the script in it. (`rich` turned the `[bold green]` tag into colours in the terminal; here you see only the words.)

For a quick experiment you do not even need the comment block. `--with` adds a library for one run only:

```bash
uv run --no-project --with six python -c "import six; print(six.__version__)"
```

```text
Installed 1 package in 4ms
1.17.0
```

`--no-project` means "do not look for a `pyproject.toml` here". Use these two tools in this order: `--with` for a five-minute experiment, a script block for a file you will keep or share, a full project for anything with more than one file.

> **Try it.** Your friend runs your `fetch.py` on a computer with no `rich` installed and no virtual environment. Which command must they type, and why does it not fail with `ModuleNotFoundError`?

<details><summary>Answer</summary>

`uv run fetch.py`. uv reads the `# /// script` block, makes a temporary environment containing `rich`, and runs the file inside it. The dependency list travels **inside the file**, so nothing has to be installed by hand. If they ran `python fetch.py` instead, the block would be only comments and the import would fail, which is the same trap as section 10.1.

</details>

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw a file box 'fetch.py'. Its first five lines are highlighted and labelled '# /// script block: requires-python >=3.11, dependencies rich'. Draw an arrow from it to a box 'uv run' and from there to a small hidden box 'cached environment: Python 3.11 + rich'. Draw a second arrow out of that box to the terminal output 'hello from a script...'. Show a note 'no .venv, no pyproject.toml, no uv.lock appear next to the file'."

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw a terminal window on the left and a folder hello-uv/.venv/bin/python on the right. Show the command 'uv run main.py' as an arrow from the terminal to a box 'uv' that does three numbered steps: '1 find pyproject.toml', '2 check .venv matches uv.lock (fix it if not)', '3 start .venv/bin/python main.py'. Below, show the terminal's own PATH unchanged, with a note 'activate would have changed this; uv run does not'."

## 7. Locking and syncing

### 7.1 What is inside `uv.lock`

The lock file is a TOML file written by uv. **You read it, you never write it.** Here are real excerpts. The header and the first package:

```text
version = 1
revision = 5
requires-python = ">=3.14"

[[package]]
name = "certifi"
version = "2026.11.20"
source = { registry = "https://pypi.org/simple" }
sdist = { url = "https://files.pythonhosted.org/packages/51/33/...certifi-2026.11.20.tar.gz", ... }
wheels = [
    { url = "https://files.pythonhosted.org/packages/6d/39/...certifi-2026.11.20-py3-none-any.whl", hash = "sha256:7422...", ... },
]
```

(Shortened with `...`; the real lines are long. Hashes and URLs are machine-independent but change with each release.) Every installed package has one `[[package]]` table with:

- the **exact version** (`2026.11.20`, not a range);
- the **source** (here the standard package index);
- a **URL and a hash** for each file it may install. The hash is a fingerprint of the file. If the file that arrives does not match, uv refuses it: a corrupted download or a tampered file cannot slip in.

And the part about your own project:

```text
[[package]]
name = "idna"
version = "3.20"
...
[[package]]
name = "requests"
version = "2.34.2"
source = { registry = "https://pypi.org/simple" }
dependencies = [
    { name = "certifi" },
    { name = "charset-normalizer" },
    { name = "idna" },
    { name = "urllib3" },
]
```

(Shortened.) Each package lists the packages it needs, so the file contains the whole tree. In our project `grep -c '^\[\[package\]\]' uv.lock` counted 12 entries: ten libraries (including `pytest` and its helpers), `colorama` (needed by pytest on Windows only), and the project itself.

The lock file is **cross-platform**: it records files for Linux, macOS, Windows and several CPU types at once, so `uv.lock` made on your laptop works on your teammate's different computer. That is why the file is long (the `charset-normalizer` entry alone lists dozens of wheels).

### 7.2 The three files and the three commands

| File | Written by | Says | In git? |
|---|---|---|---|
| `pyproject.toml` | you (and `uv add`) | what the project **accepts** (ranges) | yes |
| `uv.lock` | uv only | what was **chosen** (exact versions, hashes) | yes |
| `.venv/` | uv only | what is **installed now** | no |

And the commands that move information from one file to the next:

| Command | Direction | What it does |
|---|---|---|
| `uv lock` | `pyproject.toml` -> `uv.lock` | resolve again; update the lock if the project file changed |
| `uv sync` | `uv.lock` -> `.venv` | install and remove packages so `.venv` matches the lock |
| `uv add` / `uv remove` | you -> all three | edit `pyproject.toml`, then lock, then sync |
| `uv run` | all three | lock and sync if needed, then run your command |

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw three boxes in a row: 'pyproject.toml (requests>=2.31,<3)', 'uv.lock (requests 2.34.2 + hashes, idna 3.20, ...)', '.venv (site-packages with requests 2.34.2)'. Draw an arrow from the first to the second labelled 'uv lock (resolve)' and an arrow from the second to the third labelled 'uv sync (install)'. Add a long curved arrow above them from the first box to the third labelled 'uv add / uv run do both'. Mark box 1 and 2 with a git icon and box 3 with a crossed-out git icon."

### 7.3 `uv lock` when nothing changed

```bash
uv lock
```

```text
Resolved 12 packages in 1ms
```

Nothing new to say, so it says only that it checked. The lock file is also **stable**: uv keeps the versions it chose last time and does not jump to newer ones just because they exist. A new release of `requests` does not change your lock until you ask for it (`uv lock --upgrade-package requests`, or `uv lock --upgrade` for everything). This is the whole point: your project changes **when you decide**, not when PyPI does.

### 7.4 `--locked` and `--frozen`

Both flags exist on `uv sync` and `uv run`. They answer the question: "what should uv do if `pyproject.toml` and `uv.lock` disagree?"

| Flag | If they agree | If they disagree |
|---|---|---|
| (none) | install from the lock | **update the lock**, then install |
| `--locked` | install from the lock | **stop with an error**; change nothing |
| `--frozen` | install from the lock | **ignore** `pyproject.toml`; install what the lock says |

In words: `--locked` means "check that the lock is up to date, fail loudly if not" (this is the one for CI and for checking before you commit). `--frozen` means "use the lock as it is, do not even look at `pyproject.toml`" (fast, for builds where you trust the lock).

Let us make them disagree on purpose. In the project of section 11 (called `legacy`) we changed the pin `six==1.17.0` to `six==1.16.0` **by hand** in `pyproject.toml`, without running `uv lock`:

```bash
uv sync --locked
echo "exit code: $?"
```

```text
Resolved 7 packages in 95ms
error: The lockfile at `uv.lock` needs to be updated, but `--locked` was provided.
  cause: Requirements for `legacy==0.1.0` changed from `six==1.17` to `six==1.16`

hint: To update the lockfile, run `uv lock`.
exit code: 1
```

Read it: the error names the **cause** (the requirement for `legacy` changed), says which flag stopped it, and gives the **fix** (`uv lock`). The exit code is `1`, so a CI script stops here.

Now the other flag:

```bash
uv sync --frozen
echo "exit code: $?"
uv pip list | grep six
```

```text
Checked 6 packages in 0.14ms
exit code: 0
six                1.17.0
```

`--frozen` does not complain and does not install `1.16.0`: it ignored what you wrote in `pyproject.toml`. The environment is exactly the old lock. That is why `--frozen` is **dangerous when you are not sure the lock is fresh**: your edit is silently not applied. Finally the honest way, lock and then sync:

```bash
uv lock
uv sync --locked
```

```text
Resolved 7 packages in 8ms
Updated six v1.17.0 -> v1.16.0
Resolved 7 packages in 1ms
Prepared 1 package in 90ms
Uninstalled 1 package in 0.35ms
Installed 1 package in 2ms
 - six==1.17.0
 + six==1.16.0
```

`uv lock` printed what it changed (`Updated six v1.17.0 -> v1.16.0`); the sync then swapped exactly one package. Notice again how small the change is: one package out, one in.

> **Predict the output.** Your teammate adds a dependency to `pyproject.toml` by hand and forgets to run `uv lock`. In CI the command is `uv sync --locked`. What happens? What if the command was `uv sync --frozen`?

<details><summary>Answer</summary>

With `--locked` the job **fails** with "The lockfile at `uv.lock` needs to be updated" and exit code 1. That is the helpful outcome: the mistake is caught before it ships. With `--frozen` the job **passes**, but the new dependency is not installed (the lock does not contain it), so the program fails later with `ModuleNotFoundError`, or worse, works until someone runs that code path. For checks, prefer `--locked`.

</details>

### 7.5 Reproducible installs

"Reproducible" means: **the same inputs give the same environment, on any machine, on any day**. With `uv.lock` committed, a new teammate (or you after a disk crash) does:

```bash
git clone <your repository>
cd <project>
uv sync --locked
```

and gets exactly your versions, checked by hash. Section 11 and problem p010 make you do this for real: delete `.venv`, run one command, and see the same versions return.

What the lock does **not** reproduce: your operating system's libraries, and anything outside Python packages (a database server, say). Reproducibility of that kind is the job of containers, which the swe track handles. The lock file solves the Python-package part.

### 7.6 Upgrading on purpose

Section 7.3 said the lock does not move by itself. To move it, you ask. The three levels, from careful to bold:

| Command | Effect |
|---|---|
| `uv lock --upgrade-package requests` | newest `requests` the project's range allows; everything else stays |
| `uv lock --upgrade` | newest of **every** package the ranges allow |
| edit the range in `pyproject.toml`, then `uv lock` | needed when the new version is outside your current range |

```bash
uv lock --upgrade-package requests
```

```text
Resolved 12 packages in 125ms
```

Nothing was printed about an update because `requests` was already the newest version on the test machine. When a newer one exists, you see a line like the `Updated six v1.17.0 -> v1.16.0` of section 7.4. Upgrade one package at a time, run your tests, and commit `uv.lock` with a message that names the package: if something breaks, the culprit is one line of a diff, not fifty.

`uv tree --outdated` marks the packages for which a newer version exists. Our project had none, so it printed the plain tree.

### 7.7 Syncing with or without the dev group

A server that only **runs** your program has no use for `pytest`. `uv sync --no-dev` makes `.venv` match the lock **without** the `dev` group:

```bash
uv sync --no-dev
uv pip list
```

```text
Resolved 12 packages in 1ms
Uninstalled 5 packages in 16ms
 - iniconfig==2.3.1
 - packaging==26.4
 - pluggy==1.7.0
 - pygments==2.21.0
 - pytest==9.2.0
Package            Version
------------------ ----------
certifi            2026.11.20
charset-normalizer 3.5.3
idna               3.20
requests           2.34.2
urllib3            2.8.0
```

(Output of the two commands joined.) The five packages that only the dev group needed were removed, and `uv.lock` was not touched: it still describes **both** groups. Plain `uv sync` brings them back (`Installed 5 packages`, the same five). The lock file knows everything; `sync` chooses how much of it to install.

> **Predict the output.** After `uv sync --no-dev`, you run `uv run pytest`. What happens?

<details><summary>Answer</summary>

`uv run` checks the environment against the lock first, and by default it includes the `dev` group, so it **installs `pytest` again** and then runs it. The `--no-dev` state does not last: it describes the single `sync` command you typed, not the project. To keep a runtime-only environment, pass `--no-dev` to `uv run` as well (`uv run --no-dev main.py`). On the test machine `uv run --no-dev pytest` then failed with `error: Failed to spawn: pytest` and `No such file or directory`, which is what a missing program looks like.

</details>

## 8. Tools without a project: `uvx` and `uv tool`

Some programs are **tools**, not libraries: `ruff` (a fast code checker), `black`, `httpie`. You run them from the command line. They do not belong in your project's dependencies (or do they? a linter used by the whole team may). For "I just want to run it once" there is `uvx`.

```bash
uvx ruff --version
```

```text
Downloading ruff (10.2MiB)
 Downloaded ruff
Installed 1 package in 30ms
ruff 0.17.6
```

(Machine-specific: size, timing, version. Use the same command later and the download is skipped because uv keeps it in its cache.)

`uvx ruff` is short for `uv tool run ruff`; both gave the same result on the test machine. uv made a **temporary, isolated environment** for `ruff`, ran it, and left your project and your system Python untouched. That is what makes it safe: a tool's dependencies can never clash with yours.

Afterwards uv knew nothing permanent:

```bash
uv tool list
```

```text
No tools installed
```

To keep a tool installed so it is on your `PATH` (like `pipx` does), use `uv tool install`:

```bash
uv tool install ruff       # shown, not run
uv tool list               # lists installed tools
uv tool uninstall ruff
```

| You want | Use |
|---|---|
| to run a tool once, or in a script, without installing | `uvx NAME ...` |
| a tool permanently available in every terminal | `uv tool install NAME` |
| the tool pinned to **this project** so the whole team uses the same version | `uv add --dev NAME`, then `uv run NAME` |

The third row matters for teams. If everyone must get the same `ruff` results, put `ruff` in the project's dev group so the lock file fixes its version.

> **Try it.** You want to format code with `black` once on a colleague's laptop where you may not install anything permanent. Which command, and what is left on the laptop afterwards?

<details><summary>Answer</summary>

`uvx black .` (or `uv tool run black .`). uv builds a temporary environment, runs it, and nothing is installed into the laptop's system Python or into a project. What remains is only uv's cache (a speed-up for next time), which you can clear with `uv cache clean`.

</details>

## 9. From pip to uv

You will meet projects that use `pip` and `requirements.txt`, and you will meet old tutorials. A translation table makes you comfortable in both worlds.

### 9.1 The translation table

| pip world | uv project world |
|---|---|
| `python -m venv .venv` | `uv venv` (or nothing: automatic) |
| `source .venv/bin/activate` | not needed: `uv run` |
| `pip install requests` | `uv add requests` |
| `pip install -r requirements.txt` | `uv add -r requirements.txt` (once) |
| `pip install -e .` | automatic for `uv sync` |
| `pip uninstall requests` | `uv remove requests` |
| `pip freeze > requirements.txt` | `uv export -o requirements.txt` |
| `pip list` | `uv pip list` or `uv tree` |
| `python main.py` | `uv run main.py` |
| `pytest` (activated) | `uv run pytest` |
| `pipx run ruff` | `uvx ruff` |

The most important line is the third one: **`pip install` and `uv add` are not the same thing.** `pip install` changes the environment only. `uv add` changes `pyproject.toml`, `uv.lock` **and** the environment.

### 9.2 `uv pip`: pip's interface, uv's speed

Sometimes you have no project, only an environment you want to manage the old way. `uv pip ...` offers the familiar commands, backed by the uv engine, **without** touching `pyproject.toml` or `uv.lock`:

```bash
uv venv scratchvenv
uv pip install --python scratchvenv/bin/python six
uv pip freeze --python scratchvenv/bin/python
```

```text
Using CPython 3.14.4 interpreter at: /usr/bin/python3
Creating virtual environment at: scratchvenv
Activate with: source scratchvenv/bin/activate
Resolved 1 package in 143ms
Prepared 1 package in 13ms
Installed 1 package in 6ms
 + six==1.17.0
Using Python 3.14.4 environment at: scratchvenv
six==1.17.0
```

(Machine-specific: paths, versions, timings.) `uv pip` works on **any** environment (named with `--python`, or the active one). Use it when you follow a pip-based tutorial, or for an environment that is not a uv project.

Other commands in this family: `uv pip list`, `uv pip uninstall`, `uv pip compile requirements.in -o requirements.txt` (pin a requirements file), `uv pip sync requirements.txt` (make the environment equal a file).

### 9.3 `requirements.txt` still has uses: `uv export`

Some places do not understand `uv.lock`: older deploy scripts, some hosting services, a Docker setup you did not write. They understand `requirements.txt`. uv can **generate** one from the lock file:

```bash
uv export --no-hashes -o requirements.lock.txt
```

The file it wrote (shortened to the entries; the real file begins with two comment lines naming the command):

```text
certifi==2026.11.20
    # via requests
charset-normalizer==3.5.3
    # via requests
idna==3.20
    # via requests
requests==2.34.2
    # via legacy
six==1.16.0
    # via legacy
urllib3==2.8.0
    # via requests
```

Every package is pinned with `==`, and the `# via` comments say who needed it. Without `--no-hashes` each line also carries hashes. The direction matters: **`uv.lock` is the truth; the exported file is a copy** for tools that cannot read it. Do not edit the copy.

When a pip project has dependencies that need a condition, uv exports it as a **marker**: `colorama==0.4.6 ; sys_platform == 'win32'` appeared in an export on the test machine. The part after `;` is an *environment marker*: "install this one only on Windows".

### 9.4 A dependency spec, taken apart

You will read many lines like these (in `dependencies`, in `requirements.txt`). Problem p002 asks you to write code that takes them apart:

| Spec | Name | The rest |
|---|---|---|
| `requests>=2.31,<3` | `requests` | version range |
| `Django==5.0` | `Django` (same package as `django`) | exact version |
| `pytest[cov]>=8` | `pytest` | **extra** `cov`: optional additional packages |
| `numpy ; python_version>='3.11'` | `numpy` | environment marker after `;` |

Package names are compared in a **normalised** form: lower case, and every run of `-`, `_` and `.` counts as the same separator. So `Typing_Extensions`, `typing.extensions` and `typing-extensions` are one package. A tool that compares names without normalising will think they are different. That is a real bug source, which is why problem p004 replaces entries by normalised name.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw a two-column comparison. Left column 'pip world' with three stacked boxes: requirements.txt (file), .venv (folder), pip install (arrow from file to folder). Right column 'uv world' with pyproject.toml, uv.lock, .venv and arrows: 'uv add' touches all three, 'uv sync' goes from uv.lock to .venv. Between the columns draw a dashed arrow from uv.lock to a small file 'requirements.txt (generated copy)' labelled 'uv export'."

## 10. Common traps

### 10.1 Running code with the global Python by mistake

You type `python main.py`, not `uv run main.py`. It runs with whatever Python is first on your `PATH`, which has none of your project's libraries. The symptom is `ModuleNotFoundError: No module named 'requests'` for a library you **just** added. First check which Python you are using:

```bash
which python
uv run which python
```

The first shows the system or an activated environment; the second must end in `.venv/bin/python`. The fix is the habit: **`uv run` in front**.

### 10.2 Committing `.venv`

`.venv` holds thousands of files and is tied to your machine's path and operating system. A teammate's copy would not work. Never commit it. `uv init` already wrote `.venv` into `.gitignore`; if you start a project in another way (`uv init --bare` writes no `.gitignore`), add the line yourself. If you already committed it, remove it from git with `git rm -r --cached .venv`.

### 10.3 Hand-editing `uv.lock`

Changing a version number inside `uv.lock` does not install that version: it breaks the file, because the hashes and the dependency tree no longer match. Edit `pyproject.toml` (or use `uv add` / `uv remove`) and let uv write the lock. To upgrade one package: `uv lock --upgrade-package requests`.

### 10.4 Forgetting to commit `uv.lock`

The lock file is what makes a clone reproducible. Without it in git, each person resolves fresh and gets whatever versions are newest that day: the "works on my machine" problem returns. Check `git status` after `uv add` and commit `pyproject.toml` and `uv.lock` **together**. (Exception: a library that is only ever installed from PyPI by others may choose not to publish the lock; for applications and projects you share, commit it.)

### 10.5 Mixing `uv pip` with a project environment

In a uv project, `uv pip install something` installs into `.venv` but writes **nothing** to `pyproject.toml` or `uv.lock`. It works today, then the next `uv sync` **removes** `something` because it is not in the lock, and your program breaks with no clear reason. Rule: inside a uv project, use `uv add`. Keep `uv pip` for environments that are not uv projects.

### 10.6 Using `--frozen` where you meant `--locked`

You saw it in section 7.4: `--frozen` hides a stale lock. Use `--locked` to **check**, and keep `--frozen` for builds where you have already verified the lock.

### 10.7 A pin that is too tight, or a promise that is too wide

`requires-python = ">=3.14"` written by `uv init` on a new machine silently refuses Python 3.11 users. Lower it to what you truly support. Do the opposite for dependencies: do not leave `requests` with no bound at all if a new major version could break you; a range such as `>=2.31,<3` states both what you tested and what you trust.

### 10.8 Messages that look scary and are not

On the test machine two warnings appeared, both harmless:

- A warning that `VIRTUAL_ENV` "does not match the project environment path `.venv` and will be ignored". It appears when a **different** environment is activated in the terminal. uv ignores it and uses the project's `.venv`. Deactivate the other environment to silence it.
- A warning "Failed to hardlink files; falling back to full copy". uv normally links files from its cache instead of copying them. When the cache and the project are on different disks, links are impossible and it copies. Nothing is wrong; set `UV_LINK_MODE=copy` to make the warning disappear.

> **Try it.** A teammate says: "I ran `uv pip install pandas` in our project and it worked, but after I pulled the latest code `import pandas` fails." Give two sentences of diagnosis and the fix.

<details><summary>Answer</summary>

`uv pip install` changed only the environment, not `pyproject.toml` or `uv.lock`. When the teammate pulled and ran `uv run` or `uv sync`, uv made `.venv` match the lock file, and `pandas` was removed because the lock never mentioned it. Fix: `uv add pandas`, then commit `pyproject.toml` and `uv.lock`.

</details>

## 11. Project: convert a requirements.txt project into a locked uv project

**Goal.** Take a small project that today uses `requirements.txt` and make it a uv project with a lock file, then prove the environment can be rebuilt from nothing. Everything below was run on the test machine; the outputs are real.

### 11.1 The starting point

A folder `legacy` with two files:

```text
requirements.txt
app.py
```

`requirements.txt`:

```text
# runtime
requests>=2.31,<3   # HTTP client
six==1.17.0
```

`app.py`:

```python
import requests
import six

print("requests", requests.__version__)
print("six", six.__version__)
```

### 11.2 Step 1: bring uv into the folder

```bash
uv init --bare --python 3.11
cat pyproject.toml
```

```text
Initialized project `legacy`
[project]
name = "legacy"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = []
```

`--bare` made only `pyproject.toml`; `--python 3.11` set the **promise** `requires-python = ">=3.11"`. We left the Python choice open: uv will use any installed Python that satisfies it. Our test machine has 3.14 only, and that is fine because 3.14 satisfies `>=3.11`.

### 11.3 Step 2: import the requirements

```bash
uv add -r requirements.txt
```

```text
Using CPython 3.14.4 interpreter at: /usr/bin/python3
Creating virtual environment at: .venv
Resolved 7 packages in 134ms
Installed 6 packages in 7ms
 + certifi==2026.11.20
 + charset-normalizer==3.5.3
 + idna==3.20
 + requests==2.34.2
 + six==1.17.0
 + urllib3==2.8.0
```

One command read the file (comments and all), wrote the dependencies, created `.venv`, resolved, wrote `uv.lock` and installed. The result in `pyproject.toml`:

```text
dependencies = [
    "requests>=2.31,<3",
    "six==1.17.0",
]
```

The comments and the blank lines are gone, as they should be. The specs are kept as you wrote them. The project folder now has:

```text
.venv
app.py
pyproject.toml
requirements.txt
uv.lock
```

### 11.4 Step 3: run it

```bash
uv run app.py
```

```text
requests 2.34.2
six 1.17.0
```

### 11.5 Step 4: prove it is reproducible

The test of a lock file is to destroy the environment and rebuild it:

```bash
rm -rf .venv
uv sync --locked
uv run app.py
uv pip list
```

```text
Using CPython 3.14.4 interpreter at: /usr/bin/python3
Creating virtual environment at: .venv
Resolved 7 packages in 1ms
Installed 6 packages in 5ms
 + certifi==2026.11.20
 + charset-normalizer==3.5.3
 + idna==3.20
 + requests==2.34.2
 + six==1.17.0
 + urllib3==2.8.0
requests 2.34.2
six 1.17.0
Package            Version
------------------ ----------
certifi            2026.11.20
charset-normalizer 3.5.3
idna               3.20
requests           2.34.2
six                1.17.0
urllib3            2.8.0
```

Same six packages, same versions, from nothing. That is what "locked" means.

### 11.6 Step 5: tidy up

1. Decide what to do with `requirements.txt`. If nothing else uses it, delete it (one source of truth). If a deploy script needs it, **generate** it from the lock with `uv export` (section 9.3) so it can never drift.
2. Write a `.gitignore` containing `.venv` (and `__pycache__/`), because `--bare` did not.
3. Commit `pyproject.toml`, `uv.lock`, `app.py` (and `.python-version` if you pinned one).

```text
git add pyproject.toml uv.lock app.py .gitignore
```

(Do not run `git commit` for this practice project unless you want to; the point is to know the list.)

Problems p009 and p010 of this module are hands-on versions of this section; p008 asks you to write the conversion as code.

## Summary

- `pip` installs; it does not record, lock or manage Python versions or environments for you. uv does all of these with one tool, using the standard files, so nothing is lost if you go back to pip.
- Install uv by the route you trust (installer script, pipx, Homebrew, distribution package) and read any script before you run it. Check with `uv --version`.
- `uv python list / install / pin` manages Python versions. `.python-version` is the version you use; `requires-python` in `pyproject.toml` is the range you promise.
- `uv init` creates `pyproject.toml` (and for the non-bare forms `.python-version`, `main.py`, README, `.gitignore`). The default shape of `uv init` changes between versions; `--no-package` and `--bare` are the simple ones.
- `uv add` edits `pyproject.toml`, updates `uv.lock` and installs, all in one. `uv add --dev` puts a package in the `dev` dependency group. `uv remove` also removes the packages that were only needed by the removed one.
- `pyproject.toml` holds **ranges** (what you accept). `uv.lock` holds **exact versions and hashes** (what you use, for all platforms). `.venv` is the **installed result**. Commit the first two, never the third.
- `uv run` makes sure `.venv` matches the lock and runs your command inside it. You never have to activate anything.
- `uv lock` writes the lock from `pyproject.toml`; `uv sync` installs from the lock. `--locked` fails when the lock is out of date (use it in CI); `--frozen` ignores `pyproject.toml` (use with care).
- A script can carry its own dependencies in a `# /// script` comment block (`uv init --script`, `uv add --script`, `uv run fetch.py`); `uv run --with NAME` adds a library for one run only.
- `uv lock --upgrade-package NAME` moves one package; `uv sync --no-dev` leaves the dev group out of `.venv` without changing the lock. An unsatisfiable range stops with an error and changes no file.
- `uvx NAME` runs a tool in a temporary isolated environment; `uv tool install` keeps it; `uv add --dev` pins it per project.
- `uv pip ...` is a pip-compatible interface for environments that are not uv projects. `uv export` writes a `requirements.txt` from the lock for tools that cannot read `uv.lock`.
- Traps: global `python` instead of `uv run`; committing `.venv`; hand-editing `uv.lock`; not committing `uv.lock`; `uv pip install` inside a uv project; `--frozen` hiding a stale lock.
- pip is still right for one-off installs, for following pip-based instructions, and for understanding what the tools do.

## Checklist

Tick each one only when you can do it **without looking**.

- [ ] I can explain in one sentence why `uv add requests` is better than `pip install requests` for a project.
- [ ] I can start a project from an empty folder, add a library and a dev library, and run the program.
- [ ] I can say what `pyproject.toml`, `.python-version`, `uv.lock` and `.venv` each hold, and which go into git.
- [ ] I can explain why `requires-python` and `.python-version` are two different things.
- [ ] I can say what `uv sync --locked` does when the lock is out of date, and what `--frozen` does instead.
- [ ] I can delete `.venv` and rebuild the same versions from `uv.lock`.
- [ ] I can write a one-file script that declares its own dependencies, and run it with `uv run`.
- [ ] I can upgrade one package in the lock without touching the others.
- [ ] I can run `ruff` once with `uvx` and say what is left on the machine afterwards.
- [ ] I can translate `pip install -r requirements.txt` and `pip freeze` into uv commands, and back.
- [ ] I can read a spec such as `pytest[cov]>=8` and name its package, extra and version range.
- [ ] I can name three common traps and how to avoid them.

## Further reading

- The uv documentation (docs.astral.sh/uv): the pages "Projects", "Locking and syncing", "Tools" and "The pip interface" match sections 4 to 9 of this chapter. Command names and defaults change between versions, so read the page for your version.
- Python Packaging User Guide (packaging.python.org): "Writing your `pyproject.toml`", "Dependency groups" (PEP 735) and the specification of dependency specifiers (PEP 508), which defines extras and environment markers.
- Chapter 13, sections 12 to 15 in this course: virtual environments, pip, lock files, `pyproject.toml` anatomy.
- Chapter 1, section 3: installing and managing Python versions.
- core.30 (Rust for Python developers), section 8: uv with a Rust build backend (`uv init --lib --build-backend maturin`), if you want to see a project with compiled code.
- core.26 (Ruff and pre-commit in practice): `uv add --dev ruff`, `uv run ruff check`, and `uvx pre-commit` used on a real project.
- core.28 (Packaging and publishing): `uv build`, `uv version`, and a hand-checked wheel, in full.
- `uv help <command>` or `uv <command> --help`: always matches the version you have installed.
