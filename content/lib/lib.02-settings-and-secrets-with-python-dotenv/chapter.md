# Library 2: Settings and secrets with python-dotenv

Every real program needs a few values that are **not part of the logic**: the address of a server, the folder where files go, a debug switch, a password, an API token. If you type them into the code, three bad things happen. The code only works on your machine. You must edit the code to change a setting. And the first time you push to GitHub, your password goes with it, **forever**, because Git remembers every version.

The fix is old and simple: keep these values **outside the code**, in the *environment*, and let the program read them when it starts. The small library **python-dotenv** makes that comfortable: you write the values in a text file called `.env`, and one line of code turns them into environment variables. This chapter is a **tutorial and a reference**: you will use every main control of the library, see the real output of each, and build three small projects.

There are **no graded problems** in this module. The chapter is the whole module. Read it with a Python prompt open next to you, type the examples, change them, and break them on purpose.

By the end you can:

- **Write** a correct `.env` file: quotes, comments, empty values, `${VARIABLE}` references, several lines.
- **Load** it with `load_dotenv` or read it without side effects with `dotenv_values`, and say **which value wins** when the same name is set in two places.
- **Read** settings in your program: required ones fail early with a clear message, numbers and switches are converted from text, secrets never reach the screen.
- **Set up** a project so that no secret is ever committed: `.gitignore`, a committed `.env.example`, and a check that the two files agree.
- **Change** the file from code and from the command line (`set_key`, `unset_key`, the `dotenv` tool).
- **Avoid** the traps that surprise everyone once.

Along the way you will answer these questions:

- What is an environment variable, and why is everything in it a string?
- What is the difference between `load_dotenv` and `dotenv_values`, and when do I want each?
- If `API_URL` is set in my shell **and** in `.env`, which one does the program see?
- Why does `load_dotenv()` work when I run my script from its own folder and silently do nothing from another folder?
- How do I make `"false"` mean false?
- What must be in Git, and what must never be?
- What do I do the day a secret does leak?

Prerequisites: core.12 (files and `pathlib`), core.13 (modules, `sys.path` and virtual environments) and core.07 (exceptions). You do not need to know Git well; the few Git commands you need are explained where they appear (core.27 teaches Git in depth).

## How to use this chapter

- **Install once.** In this course the library is in an optional group: `pip install -e ".[lib]"`, or with uv, `uv pip install python-dotenv`. The command-line tool of section 10 needs one more package (`click`); the install group names it.
- Code blocks marked `python run` share **one session**, in order, like a notebook: a name defined in an early block (like `LAB` or `write`) is still there in later blocks. If you run an example on its own, copy the first block of section 1 before it.
- Every example works in a **scratch folder** (`LAB`) that the first block creates and removes at the end. Your own files and your real environment are never touched. Names are prefixed with `DEMO_` so they cannot collide with real settings.
- The text under each example is the **real output** of that code. Values that depend on the machine or on the library version are labelled.
- Where a block says "Predict the output", decide first, then open the hidden answer.
- Boxes marked "Visualise it" are optional: you can paste them into any AI chat that can draw, to see the idea as a picture. The chapter works without them.
- Section 12 is a **controls table**: every function, file rule and command of the chapter on one page. Section 13 holds **three projects**. Read them last, or jump to them when you need a pattern.

## 1. Why settings live outside the code

### 1.1 Constants, settings and secrets

A program holds three kinds of fixed values. They need different treatment.

| Kind | Example | Same everywhere? | Safe to publish? |
|---|---|---|---|
| **Constant** | `PI`, the 7 days of a week, the tax rate in your formula | yes | yes |
| **Setting** | `API_URL`, `DATA_DIR`, `DEBUG`, `TIMEOUT_SECONDS` | **no**: differs per machine and per stage (laptop, test, live) | usually yes |
| **Secret** | `API_TOKEN`, database password, signing key | no | **never** |

Constants belong in the code. Settings and secrets belong **outside** it, and secrets need extra care: they must never be in the repository, in a log or in a screenshot.

### 1.2 The mistake everyone makes once

```python
# fetch.py: do NOT do this
import requests

API_URL = "https://api.example.com"
API_TOKEN = "sk-live-9f8e7d6c5b4a"        # <- now in every copy of the repository

def get_orders():
    return requests.get(API_URL + "/orders", headers={"Authorization": "Bearer " + API_TOKEN})
```

Why this is bad, in order of how often it hurts:

1. **Git remembers.** You delete the line in the next commit, but the token is still in the old commit. Anyone who can read the history can read the token. Automatic scanners look for exactly this on public GitHub, within minutes.
2. **One code, many places.** The test server needs another URL than the live one. If the URL is in the code, you change the code (and risk shipping the wrong version) for every stage.
3. **Shared by accident.** Everyone who gets the code gets your token, including the classmate you sent the project to.

The rule that fixes all three is one of the "twelve-factor app" rules: **store configuration in the environment**, not in the code.

### 1.3 The environment: `os.environ`

Every running program has a dictionary of text settings called its **environment variables**. The operating system gives it to the program when it starts; Python shows it as `os.environ`. A **child program** you start (with `subprocess`) gets a copy.

```python run
import atexit
import io
import logging
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
from importlib.metadata import version
from pathlib import Path

from dotenv import dotenv_values, find_dotenv, get_key, load_dotenv, set_key, unset_key

LAB = Path(tempfile.mkdtemp(prefix="dotenv_lab_"))        # scratch folder for all examples
atexit.register(shutil.rmtree, LAB, ignore_errors=True)   # removed when Python ends


def write(name, text, folder=LAB):
    """Write a small file (text is dedented, the first newline is dropped) and return its path."""
    path = Path(folder) / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(textwrap.dedent(text).lstrip("\n"), encoding="utf-8")
    return path


def forget(*names):
    """Remove variables from this process's environment (cleans up after an example)."""
    for name in names:
        os.environ.pop(name, None)


print("python-dotenv", version("python-dotenv"))      # machine-specific: your version may differ

os.environ["DEMO_COLOUR"] = "blue"                    # set a variable in this process
print(os.environ["DEMO_COLOUR"])                      # read it: KeyError if it is missing
print(os.environ.get("DEMO_SIZE"))                    # None when missing
print(os.getenv("DEMO_SIZE", "medium"))               # os.getenv(name, default): the same, shorter
os.environ["DEMO_COUNT"] = "3"
print(repr(os.environ["DEMO_COUNT"]), type(os.environ["DEMO_COUNT"]).__name__)
forget("DEMO_COLOUR", "DEMO_COUNT")
```

```text
python-dotenv 1.2.4
blue
None
medium
'3' str
```

Three facts to remember from this block:

1. A missing name is a `KeyError` with `os.environ[...]`, but `None` (or your default) with `.get` and `os.getenv`.
2. **Every value is a string.** You wrote `"3"`; you cannot store the number `3`. Section 7 shows how to convert safely.
3. Changing `os.environ` changes **this process** (and the programs it starts), never your shell and never the next run. That is why a `.env` file exists: something has to set the variables **again each time** the program starts.

A child process sees what the parent set:

```python run
os.environ["DEMO_COLOUR"] = "blue"
child = subprocess.run(
    [sys.executable, "-c", "import os; print('child sees', os.environ.get('DEMO_COLOUR'))"],
    capture_output=True, encoding="utf-8",
)
print(child.stdout.strip())
forget("DEMO_COLOUR")
```

```text
child sees blue
```

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw a program as a box in the middle labelled 'my_script.py'. Above it, a dictionary-shaped card labelled 'os.environ' with three rows: DEMO_COLOUR='blue', DEMO_COUNT='3', PATH='...'. An arrow from the operating system (left) fills the card when the program starts. An arrow from the card to a child box 'subprocess' shows a copy. Below, a note: 'a change inside the program stays inside the program'. Show the quotes around '3' to make the point that every value is text."

### 1.4 What python-dotenv adds

Typing `export API_TOKEN=...` into the shell before every run is tedious and easy to forget. **python-dotenv** reads a plain text file named `.env` that lives with your project:

```text
API_URL=https://api.example.com
API_TOKEN=sk-live-9f8e7d6c5b4a
DEBUG=false
```

and with **one line at the top of your program**:

```python
from dotenv import load_dotenv
load_dotenv()
```

every `KEY=value` line becomes an entry of `os.environ`. The program then reads `os.environ["API_TOKEN"]` as if the shell had set it. The code contains no secret; the `.env` file does, and **the `.env` file is never committed** (section 8). A second file, `.env.example`, with fake values, **is** committed so that a new person knows which settings are needed.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams. The chapter works without it.)*
> "Draw a project folder as a tree. Four files: 'app.py' (green, 'committed'), '.env.example' (green, 'committed', content 'API_TOKEN=put-your-token-here'), '.env' (red, 'never committed', content 'API_TOKEN=sk-live-9f8e...'), '.gitignore' (green, content '.env'). Next to the tree, draw an arrow from '.env' through a box 'load_dotenv()' into a card 'os.environ' that app.py reads. Draw a padlock on '.env' and a 'GitHub' cloud that only receives the green files."

### 1.5 When *not* to use `.env` files

A `.env` file is a **convenience for development on your own machine**. Know where it stops.

- On a real server, in a container or in CI, the deployment system sets the real environment variables (or mounts secrets). The same code runs there **without** any `.env` file: `load_dotenv()` finds nothing and does nothing, which is exactly right.
- A `.env` file is **plain text on disk**. It protects against committing, not against someone who can read your disk. For team or company secrets use a secret manager (the cloud providers all have one) and read it at start-up.
- For settings that are long, nested or not secret (for example a list of rules), a structured file like TOML (`tomllib`, built into Python 3.11 and later) reads better than many `KEY=value` lines. The two work together: the TOML file holds the structure, the environment holds the secrets.

Rule of thumb: **one name, one place per stage.** If you cannot say where `API_URL` comes from in the live system, you have a problem; section 4 and the project in 13.3 help you answer that.

## 2. The `.env` format

The format is a small subset of what a shell script allows. It is simple, but the details (quotes, `#`, empty values) are where the surprises live, so we go slowly.

### 2.1 Lines, comments and blanks

We write the file to the scratch folder and read it with `dotenv_values`, which **parses the file and returns a dictionary without touching the environment** (section 3 explains why that is useful).

```python run
env_file = write(".env", """
    # Settings for the demo tool
    DEMO_API_URL=http://localhost:8000
    DEMO_NAME = Ada Lovelace
    DEMO_DEBUG=true

    export DEMO_REGION=eu-west
      DEMO_INDENTED=still works
""")
print(env_file.read_text(encoding="utf-8"))
for key, value in dotenv_values(env_file).items():
    print(f"{key!r:18} -> {value!r}")
```

```text
# Settings for the demo tool
DEMO_API_URL=http://localhost:8000
DEMO_NAME = Ada Lovelace
DEMO_DEBUG=true

export DEMO_REGION=eu-west
  DEMO_INDENTED=still works

'DEMO_API_URL'     -> 'http://localhost:8000'
'DEMO_NAME'        -> 'Ada Lovelace'
'DEMO_DEBUG'       -> 'true'
'DEMO_REGION'      -> 'eu-west'
'DEMO_INDENTED'    -> 'still works'
```

What the parser did:

- A line starting with `#` is a **comment**. Blank lines are ignored.
- `NAME = value` works: spaces around `=` and at the ends are removed. (A value that must **start or end with a space** needs quotes.)
- `export NAME=value` is accepted: the word `export` is dropped. This lets the same file also be loaded by a shell with `source .env`.
- Leading spaces before the name are ignored.
- The value is **everything after the `=`** up to the end of the line. It is **not** put in quotes for you and not evaluated: `NAME=Ada Lovelace` is the text `Ada Lovelace`.

### 2.2 Quotes, `#` and escape sequences

```python run
quotes = write("quotes.env", r"""
    PLAIN=hello world
    DOUBLE="two  spaces   kept"
    SINGLE='raw: $HOME and \n stay as typed'
    DOUBLE_ESCAPES="tab:\there, newline:\nnext line"
    INLINE=abc # this part is a comment
    QUOTED_THEN_COMMENT="abc" # also a comment
    URL=https://example.org/page?x=1#top
    PASSWORD_WITH_HASH=pa#ss
""")
for key, value in dotenv_values(quotes).items():
    print(f"{key:20} {value!r}")
```

```text
PLAIN                'hello world'
DOUBLE               'two  spaces   kept'
SINGLE               'raw: $HOME and \\n stay as typed'
DOUBLE_ESCAPES       'tab:\there, newline:\nnext line'
INLINE               'abc'
QUOTED_THEN_COMMENT  'abc'
URL                  'https://example.org/page?x=1#top'
PASSWORD_WITH_HASH   'pa#ss'
```

The rules these lines show:

| Written | Result | Rule |
|---|---|---|
| `PLAIN=hello world` | `'hello world'` | unquoted: trimmed text up to the end of the line |
| `"two  spaces   kept"` | spaces kept | double quotes protect spaces |
| `'raw: $HOME and \n ...'` | backslash kept as typed | **single quotes keep backslashes literal**: no escape sequences |
| `"tab:\there"` | a real tab, a real newline | **double quotes understand** `\n`, `\t`, `\\`, `\"` |
| `abc # comment` | `'abc'` | a `#` that follows **whitespace** starts a comment |
| `pa#ss`, `...#top` | kept | a `#` **without** a space before it is part of the value |

Choose the quote style on purpose: single quotes when you want backslashes kept as typed (Windows paths, passwords with `\`), double quotes when you want `\n` and `\t` to become real characters. **Neither stops `${NAME}` from being replaced** (section 2.5): that has its own switch.

> **Predict the output.** What does `dotenv_values` return for the single line `TOKEN=abc #def`? And for `TOKEN="abc #def"`? Why is the first one a classic bug for passwords?

<details><summary>Answer</summary>

`'abc'` for the first line and `'abc #def'` for the second. In the first, ` #def` (a `#` after a space) starts a comment, so the password is **cut short without any error**. A password that contains ` #` must be quoted. The safest habit: **quote every secret**, `TOKEN='abc #def'`.

</details>

### 2.3 Several lines in one value

A value in **double quotes may continue over several lines**, useful for a private key or a certificate.

```python run
multi = write("multi.env", """
    DEMO_KEY="-----BEGIN KEY-----
    line one
    line two
    -----END KEY-----"
    DEMO_AFTER=still parsed
""")
parsed = dotenv_values(multi)
print(repr(parsed["DEMO_KEY"]))
print(parsed["DEMO_AFTER"])
```

```text
'-----BEGIN KEY-----\nline one\nline two\n-----END KEY-----'
still parsed
```

For one-line storage you can also write the newline as `\n` inside double quotes (section 2.2).

### 2.4 Empty value, no value, and duplicates

```python run
edge = write("edge.env", """
    DEMO_EMPTY=
    DEMO_NO_EQUALS
    DEMO_TWICE=first
    DEMO_TWICE=second
""")
print(dict(dotenv_values(edge)))
```

```text
{'DEMO_EMPTY': '', 'DEMO_NO_EQUALS': None, 'DEMO_TWICE': 'second'}
```

Three different things:

- `DEMO_EMPTY=` gives the **empty string** `''`. The variable exists and is empty.
- `DEMO_NO_EQUALS` (a name with no `=`) gives **`None`**: "listed, but without a value". `load_dotenv` does **not** put these into the environment (section 4.1).
- The **last** line wins when a name appears twice.

We wrapped the result in `dict(...)` because the library returns an ordered dictionary subclass; it behaves like a normal `dict`.

### 2.5 References to other variables: `${NAME}`

In **every** kind of value (unquoted, double-quoted and single-quoted), `${NAME}` is replaced by the value of `NAME`, and `${NAME:-fallback}` uses `fallback` when `NAME` is not set. The lookup sees **earlier lines of the same file** first, then the real environment.

```python run
refs = write("refs.env", """
    DEMO_BASE=/srv/shop
    DEMO_DATA=${DEMO_BASE}/data
    DEMO_LOGS=${DEMO_BASE}/logs
    DEMO_MODE=${DEMO_MISSING_MODE:-development}
    DEMO_LATE=${DEMO_DEFINED_LATER}/x
    DEMO_DEFINED_LATER=/below
    DEMO_SINGLE='${DEMO_BASE}/single-quotes-do-not-stop-it'
""")
for key, value in dotenv_values(refs).items():
    print(f"{key:20} {value!r}")
print()
print(dotenv_values(refs, interpolate=False)["DEMO_DATA"])      # switch the feature off
```

```text
DEMO_BASE            '/srv/shop'
DEMO_DATA            '/srv/shop/data'
DEMO_LOGS            '/srv/shop/logs'
DEMO_MODE            'development'
DEMO_LATE            '/x'
DEMO_DEFINED_LATER   '/below'
DEMO_SINGLE          '/srv/shop/single-quotes-do-not-stop-it'

${DEMO_BASE}/data
```

Notice `DEMO_LATE`: `${...}` only sees names defined **above** it, so a reference to a name defined later becomes an empty string, silently. Define the base values first. Notice `DEMO_SINGLE`: single quotes do **not** protect a `${...}`. `interpolate=False` (a parameter of `dotenv_values` and `load_dotenv`) turns the feature off when a value really contains the characters `${`, for example a generated password. Trap 11.4 shows the damage.

### 2.6 Lines the parser cannot read

A line that is not valid (an unmatched quote, a stray word) is **skipped**. The library reports it through Python's `logging` module at the `WARNING` level, which many programs never show. To see it in the next block we print log messages to the screen.

```python run
logging.basicConfig(stream=sys.stdout, format="%(levelname)s %(name)s: %(message)s")

bad = io.StringIO("DEMO_GOOD=1\nthis line is not valid\nDEMO_ALSO_GOOD=2\n")
print(dict(dotenv_values(stream=bad)))
```

```text
WARNING dotenv.main: python-dotenv could not parse statement starting at line 2
{'DEMO_GOOD': '1', 'DEMO_ALSO_GOOD': '2'}
```

The two good lines survive and the bad one is dropped with a warning. Trap 11.8 comes back to why this matters. Also notice the `stream=` argument: `dotenv_values` reads from **any file-like object**, so you can test the parser with an `io.StringIO` and no file at all.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams. The chapter works without it.)*
> "Draw a table with three columns: 'line in the .env file', 'what the parser does', 'value in Python'. Rows: 'NAME = Ada' -> 'trims spaces' -> 'Ada'; 'TOKEN=abc #note' -> 'cuts the comment' -> 'abc'; 'TOKEN=\"abc #note\"' -> 'quotes protect' -> 'abc #note'; 'EMPTY=' -> 'empty text' -> ''; 'NO_EQUALS' -> 'no value' -> None; 'DATA=${BASE}/x' -> 'looks up BASE above' -> '/srv/x'. Colour the risky row (the unquoted #) red."

## 3. Reading without side effects: `dotenv_values`

`dotenv_values` is the **safest** function of the library: it parses a file and returns a dictionary. It sets **nothing**. That sounds small, but it is how you get settings that are easy to test and easy to combine.

```python run
settings = dotenv_values(env_file)
print(isinstance(settings, dict), len(settings))
print(settings["DEMO_API_URL"])
print("DEMO_API_URL" in os.environ)                     # False: nothing was loaded
```

```text
True 5
http://localhost:8000
False
```

Its parameters:

| Parameter | Meaning |
|---|---|
| `dotenv_path` | the file; `None` means "search for `.env`" (section 5) |
| `stream` | an open text stream instead of a path (`io.StringIO` in tests) |
| `verbose` | log a message when the file is not found |
| `interpolate` | handle `${NAME}` (default `True`) |
| `encoding` | file encoding, default `"utf-8"` |

### 3.1 Layers: files and the environment as dictionaries

Because the result is a dictionary, **layers are just dictionary merging**: later wins.

```python run
base = io.StringIO("DEMO_URL=http://localhost\nDEMO_DEBUG=true\nDEMO_NAME=base\n")
local = io.StringIO("DEMO_DEBUG=false\n")
os.environ["DEMO_NAME"] = "from-shell"

layered = {**dotenv_values(stream=base), **dotenv_values(stream=local), **{"DEMO_NAME": os.environ["DEMO_NAME"]}}
print(layered)
forget("DEMO_NAME")
```

```text
{'DEMO_URL': 'http://localhost', 'DEMO_DEBUG': 'false', 'DEMO_NAME': 'from-shell'}
```

You decide the order of layers with the order in the merge, and the program can still be tested by passing a dictionary. Section 6 turns this into a reusable function, and project 13.3 reports **which layer** every value came from.

### 3.2 `dotenv_values` or `load_dotenv`?

| You want | Use |
|---|---|
| A settings object you build once and pass around; tests that must not leak state | `dotenv_values` (a dictionary, no global change) |
| Libraries or tools that read `os.environ` themselves (an SDK that looks for `OPENAI_API_KEY`, a framework, a child process) | `load_dotenv` (changes `os.environ`) |
| To see what a file would set before loading it | `dotenv_values` |

Section 4 covers `load_dotenv`. Many programs use both: `load_dotenv()` first, then read `os.environ` through a small settings class (section 7).

## 4. Putting the file into the environment: `load_dotenv`

### 4.1 The basic call

`load_dotenv(path)` parses the file (like `dotenv_values`) and then **copies each pair into `os.environ`**. It returns `True` when the file held at least one setting and `False` when the file is missing or has none.

```python run
ENV_KEYS = list(dotenv_values(env_file))        # the names in the file, so we can clean up
print("before:", "DEMO_API_URL" in os.environ)

print("loaded:", load_dotenv(env_file))
print("after: ", os.environ["DEMO_API_URL"])
print("missing file ->", load_dotenv(LAB / "nothere.env"))
print("only a comment ->", load_dotenv(stream=io.StringIO("# nothing here\n")))
forget(*ENV_KEYS)
```

```text
before: False
loaded: True
after:  http://localhost:8000
missing file -> False
only a comment -> False
```

Two details from section 2.4 now matter. A name with an **empty** value is loaded (the variable exists and is `""`), but a name **without `=`** (value `None`) is **skipped**:

```python run
print(load_dotenv(edge))
print("empty    ->", repr(os.environ.get("DEMO_EMPTY")))
print("no value ->", repr(os.environ.get("DEMO_NO_EQUALS")))
print("twice    ->", os.environ["DEMO_TWICE"])
forget("DEMO_EMPTY", "DEMO_NO_EQUALS", "DEMO_TWICE")
```

```text
True
empty    -> ''
no value -> None
twice    -> second
```

Note that `load_dotenv` returning `True` does **not** mean "something changed". Run it twice and you get `True` both times. It only means the file had settings.

### 4.2 Which value wins: `override`

This is the question the module's outcome is about. By default **`load_dotenv` never replaces a variable that already exists** in the environment. The real environment (what the shell, the server or the CI system set) **wins** over the file.

```python run
os.environ["DEMO_NAME"] = "from-the-shell"               # pretend the shell set it
file_text = "DEMO_NAME=from-the-file\nDEMO_NEW=only-in-the-file\n"

load_dotenv(stream=io.StringIO(file_text))                # default: override=False
print("default   :", os.environ["DEMO_NAME"], "|", os.environ["DEMO_NEW"])

load_dotenv(stream=io.StringIO(file_text), override=True)
print("override  :", os.environ["DEMO_NAME"], "|", os.environ["DEMO_NEW"])
forget("DEMO_NAME", "DEMO_NEW")
```

```text
default   : from-the-shell | only-in-the-file
override  : from-the-file | only-in-the-file
```

| Setting | Who wins | When to use |
|---|---|---|
| `override=False` (default) | **the real environment**, then the file, then your defaults in code | almost always: production can overrule a file that was copied there by mistake |
| `override=True` | **the file**, then the rest | when the file is the single truth (a classroom exercise, a notebook where old shell variables confuse you) |

The same rule applies to `${NAME}` references: with the default, `${DEMO_BASE}` first looks at the real environment. The complete order, from strongest to weakest, in a well-set-up program:

1. **Command line** options you parse yourself (`--url ...`).
2. **The real environment** (shell, server, CI).
3. **The `.env` file** (with `override=False` it only fills the gaps).
4. **Defaults in the code** (`os.environ.get("TIMEOUT", "10")`).

> **Predict the output.** In your shell you ran `export DEMO_DEBUG=false`. Your `.env` says `DEMO_DEBUG=true`, and your program starts with `load_dotenv()`. What does `os.environ["DEMO_DEBUG"]` hold? What if the program called `load_dotenv(override=True)`? And how would you find out later *why* the program is in debug mode when you did not expect it?

<details><summary>Answer</summary>

`'false'` by default: the shell's value is already in `os.environ`, and `override=False` leaves it alone. With `override=True` it becomes `'true'`: the file wins. The classic confusion is the **stale shell variable**: you exported a value last week, forgot, and now every edit of `.env` seems to be ignored. To find out where a value comes from, print `os.environ.get(...)` **before** `load_dotenv`, and check the file with `dotenv_values`: if the two differ, the shell set it. Project 13.3 builds a small "where does this value come from" report.

</details>

### 4.3 Where the file is looked for

`load_dotenv` has three ways to find its file, and mixing them up is the most common first problem.

1. **An explicit path**: `load_dotenv("/path/to/.env")`. A **relative** path like `".env"` is relative to the **current working directory** (the folder you launched from), **not** to the script.
2. **No argument**: `load_dotenv()` calls `find_dotenv()`, which starts in the **folder of the file that called it** and walks **up** through the parent folders until it finds `.env`.
3. **A stream**: `load_dotenv(stream=...)`, no file at all.

Here is the difference, run for real. A small script lives in `tool/`, next to its `.env`. We run it with the working directory set to another folder:

```python run
tool = LAB / "tool"
other = LAB / "other"
other.mkdir(exist_ok=True)
write(".env", "DEMO_TOKEN=found-next-to-the-script\n", tool)
write("show.py", r'''
    import os
    from dotenv import load_dotenv

    print("load_dotenv()        ->", load_dotenv(), os.environ.get("DEMO_TOKEN"))
    os.environ.pop("DEMO_TOKEN", None)
    print('load_dotenv(".env")  ->', load_dotenv(".env"), os.environ.get("DEMO_TOKEN"))
''', tool)

run = subprocess.run([sys.executable, str(tool / "show.py")], cwd=other, capture_output=True, encoding="utf-8")
print(run.stdout, end="")
print(run.stderr, end="")
```

```text
load_dotenv()        -> True found-next-to-the-script
load_dotenv(".env")  -> False None
```

Run from the folder `other/`, `load_dotenv()` still finds `tool/.env`, because the **script's** folder is searched. The literal `".env"` looks in `other/` (the working directory) and finds nothing, **without any error**, only `False`. The next section and trap 11.1 turn this into habits.

The safest way to load a file that sits next to your script, no matter where the program is launched from:

```python
from pathlib import Path
from dotenv import load_dotenv

HERE = Path(__file__).resolve().parent
load_dotenv(HERE / ".env")
```

### 4.4 All the parameters

| Parameter | Default | Meaning |
|---|---|---|
| `dotenv_path` | `None` | file to read (a `str` or `Path`); `None` = search with `find_dotenv()` |
| `stream` | `None` | read from a file-like object instead of a path |
| `verbose` | `False` | log a message when the file is missing |
| `override` | `False` | `True`: the file replaces variables that already exist |
| `interpolate` | `True` | handle `${NAME}` references |
| `encoding` | `"utf-8"` | text encoding of the file |

The return value is a `bool`, as shown in 4.1.

### 4.5 Child programs inherit the result

Because `load_dotenv` changes `os.environ`, every program you start **afterwards** with `subprocess` inherits the loaded settings. We already saw the mechanism in 1.3; it is also why a loaded token reaches a tool such as `git` or `docker` that you start from Python. It is also a reason for care: **everything** in `os.environ` goes to every child, so never load more secrets than the program needs.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams. The chapter works without it.)*
> "Draw three stacked horizontal layers, top to bottom: 'real environment (shell, server, CI)' in dark blue, '.env file' in medium blue, 'defaults in the code' in light blue. On the right, a card 'os.environ' that shows for each name the layer it came from: DEMO_NAME from the shell (dark blue arrow), DEMO_NEW from the file, DEMO_TIMEOUT from the code default. Add a second picture with the same layers but a red banner 'override=True' which flips the top two layers."

## 5. Finding the file: `find_dotenv`

`find_dotenv` returns the path of the `.env` file as a string, or `''` when there is none. It is what `load_dotenv()` calls when you give it no path.

| Parameter | Default | Meaning |
|---|---|---|
| `filename` | `".env"` | name to look for (for example `".env.test"`) |
| `raise_error_if_not_found` | `False` | raise `OSError` instead of returning `''` |
| `usecwd` | `False` | start at the **current working directory** instead of the calling file's folder |

It searches the start folder, then its parent, then the parent of that, up to the root. **The nearest file wins.**

```python run
project = LAB / "project"
write(".env", "DEMO_WHERE=project root\n", project)
deep = project / "src" / "pkg"
deep.mkdir(parents=True)

here = Path.cwd()
os.chdir(deep)                                           # pretend we launch from project/src/pkg
found = Path(find_dotenv(usecwd=True)).resolve()
print("found:", found.relative_to(LAB.resolve()).as_posix())
print("other name:", repr(find_dotenv(".env.nowhere", usecwd=True)))
try:
    find_dotenv(".env.nowhere", raise_error_if_not_found=True, usecwd=True)
except OSError as error:
    print(type(error).__name__ + ":", error)
os.chdir(here)
```

```text
found: project/.env
other name: ''
OSError: File not found
```

Use `raise_error_if_not_found=True` when the file is **required** and a missing one would be a bug (a deployment script, for example). Use `usecwd=True` in a notebook or the REPL if `find_dotenv()` does not find your file, because there is no "calling file" in those. If no `.env` exists anywhere above you, the default `load_dotenv()` quietly loads nothing, which is correct on a server that sets real variables.

## 6. Several files: stages and personal overrides

Real projects often want more than one file:

| File | Content | Committed? |
|---|---|---|
| `.env.example` | the list of names with **fake** values and comments | **yes** |
| `.env` | shared defaults for this machine | no |
| `.env.test`, `.env.staging`, ... | values that differ per stage | no (or yes if there is no secret) |
| `.env.local` | "just me" overrides, for example `DEBUG=false` | no |

You choose the order of strength. A common one, weakest to strongest: `.env` → `.env.<stage>` → `.env.local` → the real environment. With `dotenv_values` the order is the order of the merge (section 3.1), and the function stays testable because it takes the "real environment" as a parameter:

```python run
def load_layers(folder, stage, environ=None):
    """Settings from .env < .env.<stage> < .env.local < real environment. Changes nothing global."""
    environ = os.environ if environ is None else environ
    merged = {}
    for name in (".env", f".env.{stage}", ".env.local"):
        path = Path(folder) / name
        if path.exists():
            merged.update({k: v for k, v in dotenv_values(path).items() if v is not None})
    # the real environment overrules the files, but only for names the files know about
    merged.update({k: v for k, v in environ.items() if k in merged})
    return merged


layers = LAB / "layers"
write(".env", """
    DEMO_URL=http://localhost:8000
    DEMO_DEBUG=true
    DEMO_DB=dev.sqlite
""", layers)
write(".env.test", "DEMO_DB=:memory:\n", layers)
write(".env.local", "DEMO_DEBUG=false\n", layers)

print("dev :", load_layers(layers, "dev", environ={}))
print("test:", load_layers(layers, "test", environ={}))
print("test, server sets the URL:",
      load_layers(layers, "test", environ={"DEMO_URL": "http://staging.internal"}))
```

```text
dev : {'DEMO_URL': 'http://localhost:8000', 'DEMO_DEBUG': 'false', 'DEMO_DB': 'dev.sqlite'}
test: {'DEMO_URL': 'http://localhost:8000', 'DEMO_DEBUG': 'false', 'DEMO_DB': ':memory:'}
test, server sets the URL: {'DEMO_URL': 'http://staging.internal', 'DEMO_DEBUG': 'false', 'DEMO_DB': ':memory:'}
```

Reading the output: in `dev`, `.env.local` turns debug off; in `test` the database changes; and when the (here pretended) real environment has `DEMO_URL`, it beats every file.

If you prefer `load_dotenv` for several files, remember the rule of 4.2: with the default `override=False` the **first file loaded wins**, because later ones only fill gaps. So load the **most specific file first**:

```python run
for name in (".env.local", ".env.test", ".env"):          # strongest first
    load_dotenv(layers / name)
print(os.environ["DEMO_DEBUG"], os.environ["DEMO_DB"], os.environ["DEMO_URL"])
forget("DEMO_DEBUG", "DEMO_DB", "DEMO_URL")
```

```text
false :memory: http://localhost:8000
```

> **Predict the output.** What would the line above print if the loop went through `(".env", ".env.test", ".env.local")` instead, still with `override=False`? And what if that order were used with `override=True`?

<details><summary>Answer</summary>

With `override=False` and the base file first, the base file fills `DEMO_DEBUG=true`, `DEMO_DB=dev.sqlite` and the URL, and the later files only fill gaps that no longer exist: `true dev.sqlite http://localhost:8000`. The generic file would **beat** the specific ones, the opposite of what you wanted. With `override=True` and weakest-first order, each file replaces the previous values, so you get `false :memory: http://localhost:8000`, the same as the strongest-first loop above. Both styles work; **mixing them is the bug**. Pick one, and write it in a comment next to the loop.

</details>

## 7. Reading settings in your program

Loading the file is half of the job. The other half is **reading the values in a way that fails early and clearly**. Three habits turn `os.environ` into something you can trust.

### 7.1 Required, optional, and converted

```python run
class ConfigError(Exception):
    """A setting is missing or unreadable. The message says which one and how to fix it."""


TRUE_WORDS = {"1", "true", "yes", "on"}
FALSE_WORDS = {"0", "false", "no", "off"}


def need(environ, name):
    """A required text setting: missing or empty is an error."""
    value = environ.get(name, "").strip()
    if not value:
        raise ConfigError(f"{name} is missing or empty (see .env.example)")
    return value


def as_int(environ, name, default):
    raw = environ.get(name, "").strip()
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError:
        raise ConfigError(f"{name} must be a whole number, got {raw!r}") from None


def as_bool(environ, name, default=False):
    raw = environ.get(name, "").strip().lower()
    if not raw:
        return default
    if raw in TRUE_WORDS:
        return True
    if raw in FALSE_WORDS:
        return False
    raise ConfigError(f"{name} must be true or false, got {raw!r}")


def as_list(environ, name):
    """A comma-separated list: 'a, b,,c' -> ['a', 'b', 'c']."""
    return [part.strip() for part in environ.get(name, "").split(",") if part.strip()]


sample = {"DEMO_PORT": "8080", "DEMO_DEBUG": "False", "DEMO_HOSTS": "a.example, b.example,", "DEMO_RETRIES": "three"}
print("port   :", as_int(sample, "DEMO_PORT", 80))
print("timeout:", as_int(sample, "DEMO_TIMEOUT", 10), "(default, not in the sample)")
print("debug  :", as_bool(sample, "DEMO_DEBUG"), "  but bool('False') is", bool(sample["DEMO_DEBUG"]))
print("hosts  :", as_list(sample, "DEMO_HOSTS"))
for call in (lambda: as_int(sample, "DEMO_RETRIES", 3), lambda: need(sample, "DEMO_TOKEN")):
    try:
        call()
    except ConfigError as error:
        print("ConfigError:", error)
```

```text
port   : 8080
timeout: 10 (default, not in the sample)
debug  : False   but bool('False') is True
hosts  : ['a.example', 'b.example']
ConfigError: DEMO_RETRIES must be a whole number, got 'three'
ConfigError: DEMO_TOKEN is missing or empty (see .env.example)
```

These four small functions take the mapping as a **parameter** (`environ`), so you can test them with a plain dictionary and never touch the real environment. The line `bool('False')` shows the famous trap: any non-empty string is true, including `"false"` and `"0"`. Convert deliberately.

> **Predict the output.** `os.environ["DEBUG"]` holds the text `"0"`. What does `if os.environ["DEBUG"]:` do? And `if os.environ.get("DEBUG"):` when the line in `.env` is `DEBUG=` (empty)?

<details><summary>Answer</summary>

The first is **true**: `"0"` is a non-empty string, so the debug branch runs although you meant "off". The second is **false**: the empty string is falsy, so an empty value behaves like a missing one in an `if`, even though the variable exists. Both surprises disappear when you read through `as_bool`, which treats `"0"` and `"false"` as off and the empty string as "use the default".

</details>

### 7.2 One `Settings` object, built once, with every problem reported

Reading settings all over the program (`os.environ[...]` in ten files) makes them hard to find and test. Read them **once, at start-up, into one object**, and pass it around. In the same step, collect **all** problems and report them together, so a new person does not fix them one run at a time.

(A `@dataclass` is a class whose `__init__` and `__repr__` are written for you; core.15 teaches it. Here you only need to read it as "a record with named fields".)

```python run
from dataclasses import dataclass, field


def mask(secret, show=4):
    """'abcdef123456' -> '********3456': safe for logs and screens."""
    if len(secret) <= show * 2:
        return "*" * len(secret)
    return "*" * (len(secret) - show) + secret[-show:]


@dataclass(frozen=True)
class Settings:
    api_url: str
    api_token: str = field(repr=False)          # repr=False: never printed by accident
    timeout: int = 10
    debug: bool = False
    hosts: tuple = ()

    @classmethod
    def from_environ(cls, environ):
        problems = []

        def attempt(make):
            try:
                return make()
            except ConfigError as error:
                problems.append(str(error))

        values = dict(
            api_url=attempt(lambda: need(environ, "DEMO_API_URL")),
            api_token=attempt(lambda: need(environ, "DEMO_API_TOKEN")),
            timeout=attempt(lambda: as_int(environ, "DEMO_TIMEOUT", 10)),
            debug=attempt(lambda: as_bool(environ, "DEMO_DEBUG")),
            hosts=tuple(as_list(environ, "DEMO_HOSTS")),
        )
        if problems:
            raise ConfigError("\n".join("- " + p for p in problems))
        return cls(**values)


good = {"DEMO_API_URL": "http://localhost:8000", "DEMO_API_TOKEN": "tok-1234567890", "DEMO_DEBUG": "yes"}
settings = Settings.from_environ(good)
print(settings)                                  # the token is not in the printout
print("token for logs:", mask(settings.api_token))

try:
    Settings.from_environ({"DEMO_TIMEOUT": "ten"})
except ConfigError as error:
    print("Could not start:")
    print(error)
```

```text
Settings(api_url='http://localhost:8000', timeout=10, debug=True, hosts=())
token for logs: **********7890
Could not start:
- DEMO_API_URL is missing or empty (see .env.example)
- DEMO_API_TOKEN is missing or empty (see .env.example)
- DEMO_TIMEOUT must be a whole number, got 'ten'
```

Four things happened on purpose:

- The token field has `repr=False`, so `print(settings)` and tracebacks that show the object never leak it.
- `mask` is what you print when you must show "which token is in use".
- The **frozen** dataclass cannot be changed by accident later in the program.
- The second call lists **three problems at once** (two missing values and a bad number).

### 7.3 Testing settings without files

Because `from_environ` takes a dictionary, a test needs no `.env` file and no change to the real environment:

```python run
assert Settings.from_environ(good).debug is True
assert Settings.from_environ({**good, "DEMO_DEBUG": "off"}).debug is False
assert Settings.from_environ({**good, "DEMO_TIMEOUT": "30"}).timeout == 30
print("settings tests passed")
```

```text
settings tests passed
```

When the code you test reads `os.environ` directly, pytest's `monkeypatch.setenv("NAME", "value")` sets a variable for one test and removes it afterwards (core.19). That is another reason to prefer reading **once** in one place.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams. The chapter works without it.)*
> "Draw a left-to-right pipeline with four boxes: '.env file' (text lines), 'os.environ' (dictionary of strings, quotes visible), 'Settings.from_environ' (a gate with three checkpoints labelled need, as_int, as_bool) and 'Settings object' (typed fields: str, str, int, bool, tuple; the token field has a padlock and shows ********3456). Under the gate draw a red branch labelled 'ConfigError: 3 problems at once' leaving the pipeline. Add a small note 'program code only ever sees the right-most box'."

## 8. Keeping secrets out of Git

Everything before this section makes secrets **possible to keep out** of the code. This section makes sure they **stay out**.

### 8.1 The three files

| File | Role | In Git? |
|---|---|---|
| `.env` | your real values, secrets included | **never** |
| `.env.example` | the **names** of all settings, with fake or empty values and comments | **yes** |
| `.gitignore` | tells Git to skip `.env` | **yes** |

A good `.env.example` is documentation that cannot go out of date easily, because the program fails (section 7.2) when a name from it is missing:

```text
# Copy this file to .env and fill in the real values. Never commit .env.
# Address of the service (no trailing slash)
API_URL=http://localhost:8000
# Create a token in the service's settings page
API_TOKEN=put-your-token-here
# true prints extra information; never true on a live system
DEBUG=false
```

And the lines for `.gitignore`:

```text
.env
.env.*
!.env.example
```

Read it from the top: ignore `.env`; ignore every name that starts with `.env.` (`.env.local`, `.env.test`); but a line that starts with `!` is an **exception**: do **not** ignore `.env.example`. The order matters: the exception must come **after** the broad rule.

### 8.2 Seeing it work in a real Git repository

Let us test this instead of trusting it. The next block creates a small repository **inside the scratch folder** (never in your project) and asks Git what it would do. Git must be installed (core.27 teaches it).

```python run
assert shutil.which("git"), "git is needed for this example"


def git(repo, *args):
    """Run one git command in `repo` and return its text output."""
    done = subprocess.run(["git", *args], cwd=repo, capture_output=True, encoding="utf-8")
    return (done.stdout + done.stderr).strip()


shop = LAB / "shop"
write(".env", "DEMO_API_TOKEN=sk-demo-not-a-real-token\n", shop)
write(".env.example", "DEMO_API_TOKEN=put-your-token-here\n", shop)
write("app.py", "print('hello')\n", shop)

print(git(shop, "init", "-q") or "repository created")
print("--- status BEFORE .gitignore: the secret is offered to Git")
print(git(shop, "status", "--short"))

write(".gitignore", ".env\n.env.*\n!.env.example\n", shop)
print("--- status AFTER .gitignore")
print(git(shop, "status", "--short"))
print("--- why is .env ignored?   (format: file:line:rule  path)")
print(git(shop, "check-ignore", "-v", ".env"))
print("--- and .env.example?   (a rule that starts with ! means: do NOT ignore)")
print(git(shop, "check-ignore", "-v", ".env.example"))
print("--- the verdict for each file")
for name in (".env", ".env.example"):
    ignored = subprocess.run(["git", "check-ignore", "-q", name], cwd=shop).returncode == 0
    print(f"{name:13} ignored: {ignored}")
```

```text
repository created
--- status BEFORE .gitignore: the secret is offered to Git
?? .env
?? .env.example
?? app.py
--- status AFTER .gitignore
?? .env.example
?? .gitignore
?? app.py
--- why is .env ignored?   (format: file:line:rule  path)
.gitignore:1:.env	.env
--- and .env.example?   (a rule that starts with ! means: do NOT ignore)
.gitignore:3:!.env.example	.env.example
--- the verdict for each file
.env          ignored: True
.env.example  ignored: False
```

`??` means "new file Git does not know yet". Before `.gitignore`, `.env` is in the list: one careless `git add .` and the secret is in the next commit. After it, `.env` is gone from the list and `git check-ignore -v` tells you **which rule** decides about a file: the best command when you wonder "why is my file (not) ignored?". For `.env.example` the rule it names starts with `!`: it is the exception, so the file is **not** ignored (the verdict lines use the exit code of `git check-ignore -q`: success means ignored). Make `git status --short` your habit before every commit: **read the list**.

### 8.3 The ignore that comes too late

`.gitignore` only affects files that Git does **not already track**. If `.env` was committed even once, adding it to `.gitignore` later changes nothing, and **the history still has the secret**.

```python run
late = LAB / "late"
write(".env", "DEMO_API_TOKEN=sk-demo-not-a-real-token\n", late)
git(late, "init", "-q")
git(late, "add", ".env")
git(late, "-c", "user.name=Demo", "-c", "user.email=demo@example.com", "commit", "-q", "-m", "first commit")

write(".gitignore", ".env\n", late)
print("tracked files :", git(late, "ls-files").split())
print("status        :", git(late, "status", "--short"))          # silent about .env: it is tracked

print("remove it from tracking, keep the file on disk:")
print(" ", git(late, "rm", "--cached", ".env"))
print("tracked files :", git(late, "ls-files").split())
print("but the old commit still holds the secret:")
print(" ", git(late, "show", "HEAD:.env"))
```

```text
tracked files : ['.env']
status        : ?? .gitignore
remove it from tracking, keep the file on disk:
  rm '.env'
tracked files : []
but the old commit still holds the secret:
  DEMO_API_TOKEN=sk-demo-not-a-real-token
```

Two lessons. First, **add `.gitignore` before the first commit** (put it in your project template). Second, `git rm --cached` stops tracking from now on, but the old commit still shows the token. If a **real** secret ever got committed, jump to 8.4.

### 8.4 The day a secret leaks

Do these in this order. The order is the lesson.

1. **Revoke or rotate it now.** Create a new token in the service and delete the old one. From this moment the leaked value is useless. Everything else is secondary.
2. **Check what the old token did** (the service's usage or audit log), if it has one.
3. **Remove it from the code** and put the new one in `.env`. Add the ignore rule.
4. **Clean the history** only if it matters (a public repository, or a secret that cannot be rotated). Tools like `git filter-repo` rewrite history; it changes every later commit, needs a force push and makes every collaborator re-clone. It is **a clean-up, not a fix**: copies and forks may already exist.
5. **Tell the people who need to know**, and write down how it happened.

To make step 1 rare, **stop the leak before it leaves your computer**: a pre-commit hook that scans for secrets (core.26 teaches pre-commit; `gitleaks` and `detect-secrets` are two popular scanners), and, on GitHub, the repository's secret scanning and push protection settings.

### 8.5 Other places where secrets escape

| Place | What goes wrong | What to do |
|---|---|---|
| Logs and `print` | `print(settings)`, a debug dump of `os.environ` | `repr=False` and `mask` (section 7.2); never dump the whole environment |
| Error messages and URLs | a token in a query string (`?key=...`) ends up in server logs | send tokens in a header, not in the URL |
| Shell history | `export API_TOKEN=...` typed in the terminal stays in the history file | keep the value in `.env`, not on the command line |
| Docker images | `COPY . .` copies `.env` into the image, and anyone with the image has it | add `.env*` to `.dockerignore`; pass secrets at run time |
| CI systems | secrets typed into a workflow file | use the CI system's **secrets store**; core.29 shows GitHub Actions |
| Screenshots and chats | pasting `.env` into a chat or a bug report | paste `.env.example`, or hide the values |
| Backups and cloud sync | the project folder is synced to a shared drive | keep secrets out of synced folders, or use a secret manager |

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams. The chapter works without it.)*
> "Draw a project folder in the middle. Four doors lead out of it: 'git push' (green path with a filter 'only .env.example passes'), 'docker build' (a filter '.dockerignore removes .env'), 'logs and print' (a filter 'repr=False and mask'), 'chat paste' (a stop sign). The file '.env' (red, padlock) stays inside and is blocked at every door. Add a second small panel 'the leak day' with five numbered steps in a row: 1 revoke (big, red), 2 check logs, 3 remove and ignore, 4 clean history (small, grey, labelled 'optional'), 5 tell the team."

## 9. Writing `.env` files from code: `set_key`, `get_key`, `unset_key`

Sometimes a program, a setup script or a small "init" command should **change** the file. Do not edit the text by hand with string tricks; the library keeps comments, quoting and other lines intact.

```python run
logging.getLogger("dotenv.main").setLevel(logging.ERROR)      # silence warnings that would print the scratch path

store = LAB / "store.env"                                      # does not exist yet
print(set_key(store, "DEMO_API_URL", "http://localhost:8000"))   # creates the file
print(set_key(store, "DEMO_API_TOKEN", 'a b"c'))
print(set_key(store, "DEMO_PORT", "8080", quote_mode="never"))
print(set_key(store, "DEMO_REGION", "eu-west", export=True))
print("--- the file now:")
print(store.read_text(encoding="utf-8"))
print("get_key  :", get_key(store, "DEMO_PORT"), "|", get_key(store, "DEMO_NOT_THERE"))
print("unset_key:", unset_key(store, "DEMO_PORT"))
print("again    :", unset_key(store, "DEMO_PORT"))
print(dict(dotenv_values(store)))
```

```text
(True, 'DEMO_API_URL', 'http://localhost:8000')
(True, 'DEMO_API_TOKEN', 'a b"c')
(True, 'DEMO_PORT', '8080')
(True, 'DEMO_REGION', 'eu-west')
--- the file now:
DEMO_API_URL='http://localhost:8000'
DEMO_API_TOKEN='a b"c'
DEMO_PORT=8080
export DEMO_REGION='eu-west'

get_key  : 8080 | None
unset_key: (True, 'DEMO_PORT')
again    : (None, 'DEMO_PORT')
{'DEMO_API_URL': 'http://localhost:8000', 'DEMO_API_TOKEN': 'a b"c', 'DEMO_REGION': 'eu-west'}
```

What to read in this output:

- `set_key(path, key, value)` returns a tuple `(True, key, value)`, creates the file if it does not exist, and **replaces** the line if the key is already there.
- `quote_mode` has three settings: `"always"` (the default: every value in single quotes), `"auto"` (quotes only when a value needs them) and `"never"` (the value exactly as given, which can produce a file that does not parse back, for example with spaces).
- `export=True` writes `export NAME=...`, handy when you also `source` the file in a shell script.
- `get_key` returns `None` for a missing key; `unset_key` returns `(True, key)` when it removed a line and `(None, key)` when there was nothing to remove.
- Each call reads and rewrites the **whole file**. For many changes, edit once and write once yourself.

You would use this for the **first-run setup** of a tool: ask the user for the token with `getpass` (so it is not shown on the screen), then `set_key(".env", "API_TOKEN", token)`.

## 10. The `dotenv` command-line tool

The package ships a small tool to read and change the file **without writing Python**. It needs the `cli` extra (`pip install "python-dotenv[cli]"`, which adds `click`); the course's `lib` group already includes it. You can run it as `dotenv ...` or, always working, as `python -m dotenv ...`. We call it from Python so that you see the real output:

```python run
def dotenv_cli(*args, folder=LAB, env=None):
    """Run `python -m dotenv ...` in `folder`; return its text output."""
    done = subprocess.run([sys.executable, "-m", "dotenv", *args], cwd=folder,
                          capture_output=True, encoding="utf-8", env=env)
    return (done.stdout + done.stderr).strip()


cli = LAB / "cli"
write(".env", """
    DEMO_API_URL=http://localhost:8000
    DEMO_API_TOKEN=abc123
""", cli)

print(">>> dotenv list")
print(dotenv_cli("list", folder=cli))
print(">>> dotenv get DEMO_API_TOKEN")
print(dotenv_cli("get", "DEMO_API_TOKEN", folder=cli))
print(">>> dotenv set DEMO_MODE debug")
print(dotenv_cli("set", "DEMO_MODE", "debug", folder=cli))
print(">>> dotenv list --format=json")
print(dotenv_cli("list", "--format=json", folder=cli))
print(">>> dotenv list --format=export")
print(dotenv_cli("list", "--format=export", folder=cli))
print(">>> dotenv unset DEMO_MODE")
print(dotenv_cli("unset", "DEMO_MODE", folder=cli))
print(">>> dotenv -f missing.env list")
print(dotenv_cli("-f", "missing.env", "list", folder=cli))
```

```text
>>> dotenv list
DEMO_API_TOKEN=abc123
DEMO_API_URL=http://localhost:8000
>>> dotenv get DEMO_API_TOKEN
abc123
>>> dotenv set DEMO_MODE debug
DEMO_MODE=debug
>>> dotenv list --format=json
{
  "DEMO_API_TOKEN": "abc123",
  "DEMO_API_URL": "http://localhost:8000",
  "DEMO_MODE": "debug"
}
>>> dotenv list --format=export
export DEMO_API_TOKEN=abc123
export DEMO_API_URL=http://localhost:8000
export DEMO_MODE=debug
>>> dotenv unset DEMO_MODE
Successfully removed DEMO_MODE
>>> dotenv -f missing.env list
Error opening env file: [Errno 2] No such file or directory: 'missing.env'
```

The commands, with the options we saw in the `--help` text:

| Command | What it does |
|---|---|
| `dotenv list` | show all pairs; `--format` is `simple` (default), `json`, `shell` or `export` |
| `dotenv get NAME` | print one value |
| `dotenv set NAME VALUE` | add or replace one line |
| `dotenv unset NAME` | remove a line |
| `dotenv run -- COMMAND ...` | run `COMMAND` with the file's variables in its environment |
| `-f PATH` (before the command) | use another file than `./.env` |
| `-q always|auto|never`, `-e true` | quote mode and `export` for `set` |

The most useful one is **`run`**: it lets you use a `.env` file with a program that has **no** `load_dotenv()` in it (a script you did not write, a tool like `uvicorn`):

```python run
os.environ["DEMO_MODE"] = "from-the-shell"
show_env = "import os; print(os.environ.get('DEMO_API_TOKEN'), os.environ.get('DEMO_MODE'))"
write(".env", "DEMO_API_TOKEN=abc123\nDEMO_MODE=from-the-file\n", cli)

print("run (default)  :", dotenv_cli("run", "--", sys.executable, "-c", show_env, folder=cli))
print("--override     :", dotenv_cli("run", "--override", "--", sys.executable, "-c", show_env, folder=cli))
print("--no-override  :", dotenv_cli("run", "--no-override", "--", sys.executable, "-c", show_env, folder=cli))
forget("DEMO_MODE")
```

```text
run (default)  : abc123 from-the-file
--override     : abc123 from-the-file
--no-override  : abc123 from-the-shell
```

Read the three lines together with section 4.2: `--override` and `--no-override` are the same switch as `override=True` and `override=False`. **Careful: the default of `dotenv run` is the opposite of `load_dotenv`.** With no flag the **file wins** (first line equals the second), and only `--no-override` lets the shell's value win. Say the flag out loud in scripts. The shell's own environment is **not** changed by `run`; only the child program sees the file's values.

## 11. Common traps

Nine surprises, each with a short demonstration. Most come from the same root: python-dotenv is forgiving. A missing file, a bad line, a missing name: none of them raises an error by default. The program carries on with the wrong values.

### 11.1 A relative path depends on where you launch from

```python run
write(".env", "DEMO_URL=http://localhost\n", LAB / "trap1")
here = Path.cwd()

os.chdir(LAB / "trap1")
print("launched inside the project folder:", load_dotenv(".env"))
forget("DEMO_URL")

elsewhere = LAB / "elsewhere"
elsewhere.mkdir(exist_ok=True)
os.chdir(elsewhere)                                            # same project, launched from another folder
print("launched from another folder      :", load_dotenv(".env"))
print("path built from the project folder:", load_dotenv(LAB / "trap1" / ".env"))
forget("DEMO_URL")
os.chdir(here)
```

```text
launched inside the project folder: True
launched from another folder      : False
path built from the project folder: True
```

`".env"` means "in the folder I was started from". Build the path from `Path(__file__)` (section 4.3) or pass `raise_error_if_not_found=True` to `find_dotenv` for a file you cannot do without. A quick check that costs nothing: **print the return value** of `load_dotenv` while you set up a project.

### 11.2 The stale shell variable

You edit `.env` and nothing changes. The reason is usually a variable that is **already** in the environment and `override=False`.

```python run
os.environ["DEMO_URL"] = "http://old.example"           # exported last week, forgotten
trap2 = write(".env", "DEMO_URL=http://new.example\nDEMO_TIMEOUT=5\n", LAB / "trap2")
load_dotenv(trap2)
print("program sees:", os.environ["DEMO_URL"])

overruled = {k: (os.environ[k], v) for k, v in dotenv_values(trap2).items()
             if k in os.environ and os.environ[k] != v}
print("environment beats the file for:", overruled)
forget("DEMO_URL", "DEMO_TIMEOUT")
```

```text
program sees: http://old.example
environment beats the file for: {'DEMO_URL': ('http://old.example', 'http://new.example')}
```

The last three lines are a **diagnostic you can keep**: compare the file with the environment and list the names where they disagree. Fix by removing the old variable (`unset NAME` in the shell, or restart the terminal), or by using `override=True` on purpose.

### 11.3 Everything is text

```python run
raw = {"DEMO_COUNT": "10", "DEMO_OTHER": "9", "DEMO_DEBUG": "false"}
print(raw["DEMO_COUNT"] + raw["DEMO_OTHER"])                 # joining text, not adding numbers
print(max(raw["DEMO_COUNT"], raw["DEMO_OTHER"]))              # text order: '9' > '10'
print(bool(raw["DEMO_DEBUG"]))                                # any non-empty text is True
print(int(raw["DEMO_COUNT"]) + int(raw["DEMO_OTHER"]))        # convert first
```

```text
109
9
True
19
```

Convert in **one place** (section 7) and give the converters clear errors.

### 11.4 `${` and ` #` change values you meant literally

```python run
generated = io.StringIO("DEMO_PW_BAD=pa${word}s\nDEMO_PW_NO_SWITCH='pa${word}s'\nDEMO_PW_HASH=ab #cd\nDEMO_PW_QUOTED='ab #cd'\n")
print(dict(dotenv_values(stream=generated)))
generated.seek(0)
print(dict(dotenv_values(stream=generated, interpolate=False)))
```

```text
{'DEMO_PW_BAD': 'pas', 'DEMO_PW_NO_SWITCH': 'pas', 'DEMO_PW_HASH': 'ab', 'DEMO_PW_QUOTED': 'ab #cd'}
{'DEMO_PW_BAD': 'pa${word}s', 'DEMO_PW_NO_SWITCH': 'pa${word}s', 'DEMO_PW_HASH': 'ab', 'DEMO_PW_QUOTED': 'ab #cd'}
```

With the default settings, `pa${word}s` quietly becomes `pas` (the unknown name is replaced by nothing), even inside single quotes, and ` #cd` is cut off the unquoted value. With `interpolate=False` the `${...}` survives, but the unquoted ` #cd` is still a comment: **quotes** fix that one. A password generator that can produce `${` or ` #` is a good reason to quote every secret and to pass `interpolate=False`.

### 11.5 Loading too late

If a module reads `os.environ` **when it is imported**, `load_dotenv` must run **before** that import.

```python run
app = LAB / "app"
write(".env", "DEMO_URL=http://from-the-file\n", app)
write("settings.py", '''
    import os
    URL = os.environ.get("DEMO_URL", "NOT SET")        # read once, when the module is imported
''', app)
write("main_wrong.py", '''
    from pathlib import Path
    import settings                                       # imported first: URL is fixed here
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).with_name(".env"))
    print("wrong order:", settings.URL)
''', app)
write("main_right.py", '''
    from pathlib import Path
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).with_name(".env"))         # load first ...
    import settings                                       # ... then import
    print("right order:", settings.URL)
''', app)

forget("DEMO_URL")
for script in ("main_wrong.py", "main_right.py"):
    done = subprocess.run([sys.executable, script], cwd=app, capture_output=True, encoding="utf-8")
    print((done.stdout + done.stderr).strip())
```

```text
wrong order: NOT SET
right order: http://from-the-file
```

Better than a careful import order: do not read the environment at import time. Build the `Settings` object in a function (section 7.2) and call it from `main()` **after** `load_dotenv`.

### 11.6 A missing name becomes the word `None`

```python run
environ = {}                                                  # DEMO_HOST was never set
host = environ.get("DEMO_HOST")
print(f"connecting to http://{host}:8000")                    # no error: the text 'None'

try:
    need(environ, "DEMO_HOST")
except ConfigError as error:
    print("with need():", error)
```

```text
connecting to http://None:8000
with need(): DEMO_HOST is missing or empty (see .env.example)
```

`.get` without a default **hides** the missing name until something fails far away ("cannot resolve host None"). For required settings use `os.environ[...]` or `need`.

### 11.7 Empty is not missing

```python run
load_dotenv(stream=io.StringIO("DEMO_TOKEN=\n"))
print("name exists      :", "DEMO_TOKEN" in os.environ)
print("value            :", repr(os.environ["DEMO_TOKEN"]))      # no KeyError
print("if os.environ.get:", bool(os.environ.get("DEMO_TOKEN")))
forget("DEMO_TOKEN")
```

```text
name exists      : True
value            : ''
if os.environ.get: False
```

A person who copied `.env.example` and forgot to fill in `API_TOKEN=` gets an **empty** token, not a missing one: no `KeyError`, and the service later answers `401 Unauthorized`. `need` (section 7.1) treats empty like missing for exactly this reason.

### 11.8 A broken line is skipped, not reported

```python run
logging.getLogger("dotenv.main").setLevel(logging.WARNING)    # show the library's warnings again
broken = io.StringIO("DEMO_API_URL=http://localhost\nAPI KEY=abc\nDEMO_TOKEN='no closing quote\nDEMO_TIMEOUT=5\n")
values = dict(dotenv_values(stream=broken))
print(values)

expected = {"DEMO_API_URL", "DEMO_TOKEN", "DEMO_TIMEOUT"}
print("names the program needs but did not get:", sorted(expected - set(values)))
```

```text
{'DEMO_API_URL': 'http://localhost', 'DEMO_TIMEOUT': '5'}
names the program needs but did not get: ['DEMO_TOKEN']
```

Two lines were dropped; the only trace is a log warning that most programs never display (we turned logging on in section 2.6). The defence is the one you already have: **check that every required name arrived** (`need`, or the set difference above).

### 11.9 `load_dotenv` changes the whole process

```python run
def test_one():
    load_dotenv(stream=io.StringIO("DEMO_FLAG=on\n"))         # this test loads a file ...

def test_two():
    return os.environ.get("DEMO_FLAG")                        # ... and this one expects a clean environment

test_one()
print("second test sees:", test_two())
forget("DEMO_FLAG")
print("after cleanup   :", test_two())
```

```text
second test sees: on
after cleanup   : None
```

In tests, in libraries and in notebooks that import other people's code, a global change leaks into everything that runs afterwards. In a **library**, never call `load_dotenv` at all: let the **application** decide. In **tests**, prefer `dotenv_values` and pass the dictionary in, or use `monkeypatch.setenv`, which undoes itself.

## 12. The controls on one page

Everything in this chapter, grouped by the question you are asking.

### 12.1 The six functions of `python-dotenv`

| Call | Returns | Changes `os.environ`? | Notes |
|---|---|---|---|
| `dotenv_values(dotenv_path=None, stream=None, verbose=False, interpolate=True, encoding="utf-8")` | dict of `name -> str` (or `None` for a name without `=`) | **no** | the safe one; `stream=io.StringIO(...)` for tests |
| `load_dotenv(dotenv_path=None, stream=None, verbose=False, override=False, interpolate=True, encoding="utf-8")` | `True` if the file had settings, else `False` | **yes**, for names not yet set (unless `override=True`) | never raises for a missing file |
| `find_dotenv(filename=".env", raise_error_if_not_found=False, usecwd=False)` | path as `str`, or `''` | no | walks up from the calling file (or the cwd with `usecwd=True`); nearest wins |
| `set_key(dotenv_path, key_to_set, value_to_set, quote_mode="always", export=False)` | `(True, key, value)` | no | creates the file; replaces an existing line |
| `get_key(dotenv_path, key_to_get)` | the value, or `None` | no | reads the file, not the environment |
| `unset_key(dotenv_path, key_to_unset, quote_mode="always")` | `(True, key)` or `(None, key)` | no | `None` when there was no such line |

### 12.2 The `.env` syntax on one card

| You write | You get |
|---|---|
| `# text` on its own line | a comment |
| `NAME=value` or `NAME = value` | `'value'` (ends trimmed) |
| `export NAME=value` | the same, `export` is ignored |
| `NAME="a b"` / `NAME='a b'` | `'a b'` (quotes removed, inner spaces kept) |
| `NAME="a\nb"` | a real newline (double quotes only); in single quotes the backslash stays |
| `NAME=abc # note` | `'abc'` (a `#` after a space starts a comment) |
| `NAME=pa#ss` | `'pa#ss'` (no space before `#`: part of the value) |
| `NAME=` | `''` (exists, empty) |
| `NAME` | `None` (not loaded by `load_dotenv`) |
| `NAME="line1`⏎`line2"` | a value over several lines (double quotes) |
| `B=${A}/x`, `B=${A:-fallback}` | replaced from earlier lines, then the environment; unknown becomes `''` or the fallback; works in single quotes too |
| the same name twice | the last one wins |
| an invalid line | skipped, warning in the log |

### 12.3 Who wins (strongest first)

| Rank | Source | Note |
|---|---|---|
| 1 | command-line options | you parse them |
| 2 | the real environment | wins over the file with the default `override=False` |
| 3 | the `.env` file(s) | strongest-first loading order when you call `load_dotenv` several times; later wins in a dict merge |
| 4 | defaults in the code | `os.environ.get(name, default)`, `as_int(..., default)` |

`override=True` swaps ranks 2 and 3.

### 12.4 Reading and changing the environment (standard library)

| Call | Returns / does | Missing name |
|---|---|---|
| `os.environ["NAME"]` | the text | `KeyError` |
| `os.environ.get("NAME")`, `os.getenv("NAME")` | the text or `None` | `None` |
| `os.environ.get("NAME", "x")`, `os.getenv("NAME", "x")` | the text or your default | the default |
| `"NAME" in os.environ` | `True` / `False` | `False` |
| `os.environ["NAME"] = "text"` | sets it for this process and its children | creates it |
| `os.environ.pop("NAME", None)` | removes it | nothing happens |
| `dict(os.environ)` / `os.environ.copy()` | a plain copy | |
| `subprocess.run(..., env=mapping)` | the child gets exactly `mapping` instead of a copy of `os.environ` | |

### 12.5 The helper functions built in this chapter

| Name | Section | Purpose |
|---|---|---|
| `write`, `forget` | 1.3 | scratch files and cleanup for the examples |
| `need(environ, name)` | 7.1 | required text; missing or empty raises `ConfigError` |
| `as_int`, `as_bool`, `as_list` | 7.1 | convert text, with clear errors |
| `Settings.from_environ(environ)` | 7.2 | all settings in one frozen object, all problems at once |
| `mask(secret)` | 7.2 | `********3456` for logs |
| `load_layers(folder, stage, environ)` | 6 | `.env` < `.env.<stage>` < `.env.local` < real environment |

### 12.6 The command line

| Command | Does |
|---|---|
| `dotenv list [--format simple\|json\|shell\|export]` | show the file |
| `dotenv get NAME`, `dotenv set NAME VALUE`, `dotenv unset NAME` | read, write, remove one line |
| `dotenv -f PATH ...` | use another file |
| `dotenv run [--override\|--no-override] -- COMMAND` | run `COMMAND` with the file's variables; **the file wins by default** (the opposite of `load_dotenv`) |
| `git status --short` | what would be committed; read it before every commit |
| `git check-ignore -v PATH` | which rule ignores a file |
| `git ls-files` | which files Git tracks |
| `git rm --cached PATH` | stop tracking, keep the file on disk |

### 12.7 What you can catch

| What happens | You see |
|---|---|
| name missing with `os.environ["X"]` | `KeyError` |
| `find_dotenv(raise_error_if_not_found=True)` finds nothing | `OSError` |
| `load_dotenv` finds nothing | `False`, no exception |
| a line cannot be parsed | skipped, log warning only |
| `int("three")` in your own conversion | `ValueError`; turn it into a `ConfigError` with the setting's name |

## 13. Three projects

Each project is built from the controls above. They are written as functions that **return data**, and one place that prints, so you can reuse and test them (core.19).

### 13.1 Project: a command-line script that reads its API address and token from `.env`

**The goal.** A small tool, `apicheck`, calls one path of a web API and prints the answer. The address and the token come from `.env`, the real environment can overrule them, the token is never printed in full, and a missing or empty setting gives a short message and exit code `2`.

**The plan.**

1. `load_settings(env_path, environ)`: read the file with `dotenv_values` (no global change), let the real environment win, check both names, collect **all** problems.
2. `call(url, token, path)`: one request with `urllib`; an HTTP error is an answer, not a crash.
3. `main(argv, environ)`: arguments with `argparse` (`path`, `--env-file`, `--show`); returns an **exit code**: `0` fine, `1` the API said no, `2` bad configuration.

First, a **fake API** on your own machine so the example needs no internet and no account. It only answers when the header is `Authorization: Bearer good-token-123`. (It is plain standard library: `http.server`, see swe.02.)

```python run
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer


class FakeApi(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.headers.get("Authorization") != "Bearer good-token-123":
            status, body = 401, {"error": "bad or missing token"}
        elif self.path == "/orders":
            status, body = 200, {"orders": 3}
        else:
            status, body = 404, {"error": "no such path"}
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):          # keep the console quiet
        pass


server = HTTPServer(("127.0.0.1", 0), FakeApi)           # port 0: the system picks a free port
threading.Thread(target=server.serve_forever, daemon=True).start()
atexit.register(server.shutdown)
PORT = server.server_address[1]
print("fake API is running (the port is chosen by your system)")
```

```text
fake API is running (the port is chosen by your system)
```

Now the tool itself, written to a file in the scratch folder:

```python run
TOOL_DIR = LAB / "apicheck"
write("apicheck.py", r'''
    """apicheck: call one path of an API; address and token come from .env."""
    import argparse
    import json
    import os
    import sys
    import urllib.error
    import urllib.request
    from pathlib import Path

    from dotenv import dotenv_values

    HERE = Path(__file__).resolve().parent
    REQUIRED = ("API_URL", "API_TOKEN")


    class ConfigError(Exception):
        """A required setting is missing or wrong; the message lists every problem."""


    def mask(secret, show=4):
        if len(secret) <= show * 2:
            return "*" * len(secret)
        return "*" * (len(secret) - show) + secret[-show:]


    def load_settings(env_path, environ):
        """The file first, the real environment on top. Nothing global is changed."""
        values = {k: v for k, v in dotenv_values(env_path).items() if v is not None}
        values.update({name: environ[name] for name in REQUIRED if name in environ})
        problems = [f"{name} is missing or empty (see .env.example)"
                    for name in REQUIRED if not values.get(name, "").strip()]
        url = values.get("API_URL", "").strip().rstrip("/")
        if url and not url.startswith(("http://", "https://")):
            problems.append("API_URL must start with http:// or https://")
        if problems:
            raise ConfigError("\n".join("- " + p for p in problems))
        return url, values["API_TOKEN"].strip()


    def call(url, token, path):
        request = urllib.request.Request(url + path, headers={"Authorization": "Bearer " + token})
        try:
            with urllib.request.urlopen(request, timeout=5) as response:
                return response.status, json.loads(response.read())
        except urllib.error.HTTPError as error:        # 401, 404, ...: an answer, not a crash
            return error.code, json.loads(error.read())


    def main(argv=None, environ=None):
        environ = os.environ if environ is None else environ
        parser = argparse.ArgumentParser(description=__doc__)
        parser.add_argument("path", nargs="?", default="/orders", help="path to request (default /orders)")
        parser.add_argument("--env-file", default=str(HERE / ".env"), help="settings file (default: next to this script)")
        parser.add_argument("--show", action="store_true", help="show the settings in use (token masked)")
        args = parser.parse_args(argv)
        try:
            url, token = load_settings(args.env_file, environ)
        except ConfigError as error:
            print("Cannot start:\n" + str(error), file=sys.stderr)
            return 2
        if args.show:
            print("API_URL   =", url)
            print("API_TOKEN =", mask(token))
        status, body = call(url, token, args.path)
        print(status, json.dumps(body))
        return 0 if status == 200 else 1


    if __name__ == "__main__":
        sys.exit(main())
''', TOOL_DIR)

write(".env.example", """
    # Copy to .env and fill in. Never commit .env.
    API_URL=http://localhost:8000
    API_TOKEN=put-your-token-here
""", TOOL_DIR)


def run_tool(*args, extra_env=None):
    """Run the tool from a DIFFERENT folder, like a user would; return (exit code, output)."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("API_")}
    env.update(extra_env or {})
    done = subprocess.run([sys.executable, str(TOOL_DIR / "apicheck.py"), *args],
                          capture_output=True, encoding="utf-8", env=env, cwd=LAB)
    return done.returncode, (done.stdout + done.stderr).replace(str(PORT), "<port>").strip()


write(".env", f"API_URL=http://127.0.0.1:{PORT}/\nAPI_TOKEN=good-token-123\n", TOOL_DIR)
def say(label, result):
    code, text = result
    print(f"{label} (exit code {code})")
    for line in text.splitlines():
        print("    " + line)


say("1. normal run", run_tool())
say("2. another path", run_tool("/nothing"))
say("3. show the settings", run_tool("--show"))
```

```text
1. normal run (exit code 0)
    200 {"orders": 3}
2. another path (exit code 1)
    404 {"error": "no such path"}
3. show the settings (exit code 0)
    API_URL   = http://127.0.0.1:<port>
    API_TOKEN = **********-123
    200 {"orders": 3}
```

Run 3 shows the **mask** and that a trailing `/` in `API_URL` is cleaned. Now the failures, which are as important as the success:

```python run
# a wrong token in the file
write(".env", f"API_URL=http://127.0.0.1:{PORT}\nAPI_TOKEN=wrong-token\n", TOOL_DIR)
say("4. wrong token in the file", run_tool())
# the real environment overrules the file
say("5. shell sets the token", run_tool(extra_env={"API_TOKEN": "good-token-123"}))

# empty token and a bad address
write(".env", "API_URL=localhost:8000\nAPI_TOKEN=\n", TOOL_DIR)
say("6. broken settings", run_tool())

# no file at all
(TOOL_DIR / ".env").unlink()
say("7. no .env file", run_tool())
```

```text
4. wrong token in the file (exit code 1)
    401 {"error": "bad or missing token"}
5. shell sets the token (exit code 0)
    200 {"orders": 3}
6. broken settings (exit code 2)
    Cannot start:
    - API_TOKEN is missing or empty (see .env.example)
    - API_URL must start with http:// or https://
7. no .env file (exit code 2)
    Cannot start:
    - API_URL is missing or empty (see .env.example)
    - API_TOKEN is missing or empty (see .env.example)
```

Read the exit codes: `1` when the API refused, `2` when the tool could not even start, and in run 5 the **shell variable beat the wrong token in the file**, exactly the rule of section 4.2, written by hand with a dictionary update. Run 6 reports **both** problems at once, and run 7 (no file) reports that both names are missing instead of crashing with a traceback.

**Try it.**

1. Add an optional `API_TIMEOUT` setting (whole seconds, default 5) and use it in `urlopen`. Which helper from section 7 do you reuse?
2. Add `--env-file .env.staging` to the instructions in a short `README`. What does the tool print if that file is missing, and is that what you want?

<details><summary>Answer</summary>

1. Reuse `as_int(values, "API_TIMEOUT", 5)`, with the same `ConfigError` for a bad number. Return the timeout from `load_settings` (a third value, or better: a small `Settings` object as in 7.2) and pass it to `call(url, token, path, timeout)`.
2. `dotenv_values` returns an **empty dictionary** for a missing file, so the tool prints "API_URL is missing or empty" and "API_TOKEN is missing or empty", which is correct but not specific. A friendlier message checks `Path(args.env_file).exists()` first and says "settings file not found: ...". Decide whether a missing file is an error (a deployment tool) or normal (a server that sets real variables): the answer changes the code.

</details>

### 13.2 Project: `envcheck`, a settings doctor

**The goal.** One command that answers "is my project set up safely?": it compares `.env` with `.env.example`, finds placeholders and empty values, and asks Git whether `.env` is ignored or, worse, already tracked.

**The plan.**

1. `compare(example_path, env_path)`: names missing, names not documented, empty values, values still equal to a placeholder.
2. `git_findings(folder)`: `git check-ignore -q` and `git ls-files --error-unmatch` (the exit code is the answer, so no output parsing).
3. `report(findings)`: one line per finding; exit code `1` when there is anything to fix.

```python run
PLACEHOLDERS = ("put-your", "changeme", "your-", "xxx", "<")


def compare(example_path, env_path):
    example = dotenv_values(example_path)
    actual = dotenv_values(env_path)
    findings = []
    for name in example:
        if name not in actual:
            findings.append(("MISSING", name, "listed in .env.example but not in .env"))
    for name in actual:
        if name not in example:
            findings.append(("UNDOCUMENTED", name, "in .env but not in .env.example"))
    for name, value in actual.items():
        if name not in example:
            continue
        if not (value or "").strip():
            findings.append(("EMPTY", name, "has no value"))
        elif any(word in value.lower() for word in PLACEHOLDERS):
            findings.append(("PLACEHOLDER", name, "still looks like the example value"))
    return findings


def git_findings(folder, filename=".env"):
    """Ask Git: is the secrets file ignored? is it already tracked? (the exit code is the answer)"""
    def exit_code(*args):
        return subprocess.run(["git", *args], cwd=folder, capture_output=True).returncode

    if exit_code("rev-parse", "--is-inside-work-tree") != 0:
        return [("NO-GIT", filename, "folder is not a Git repository; nothing to check")]
    findings = []
    if exit_code("ls-files", "--error-unmatch", filename) == 0:
        findings.append(("TRACKED", filename, "Git already tracks it: revoke the secrets (section 8.4)"))
    elif exit_code("check-ignore", "-q", filename) != 0:
        findings.append(("NOT-IGNORED", filename, "add it to .gitignore before the first commit"))
    return findings


def report(findings):
    if not findings:
        print("all good")
        return 0
    for kind, name, detail in findings:
        print(f"{kind:13} {name:14} {detail}")
    return 1


# project A: everything right
good = LAB / "doctor_good"
write(".env.example", "DEMO_API_URL=http://localhost:8000\nDEMO_API_TOKEN=put-your-token-here\n", good)
write(".env", "DEMO_API_URL=http://localhost:8000\nDEMO_API_TOKEN=tok-1234567890\n", good)
write(".gitignore", ".env\n", good)
git(good, "init", "-q")
print("project A:")
code = report(compare(good / ".env.example", good / ".env") + git_findings(good))
print("exit code", code)

# project B: several mistakes
bad = LAB / "doctor_bad"
write(".env.example", "DEMO_API_URL=http://localhost:8000\nDEMO_API_TOKEN=put-your-token-here\nDEMO_DEBUG=false\n", bad)
write(".env", "DEMO_API_URL=\nDEMO_API_TOKEN=put-your-token-here\nDEMO_OLD_KEY=abc\n", bad)
git(bad, "init", "-q")
print("\nproject B:")
code = report(compare(bad / ".env.example", bad / ".env") + git_findings(bad))
print("exit code", code)
```

```text
project A:
all good
exit code 0

project B:
MISSING       DEMO_DEBUG     listed in .env.example but not in .env
UNDOCUMENTED  DEMO_OLD_KEY   in .env but not in .env.example
EMPTY         DEMO_API_URL   has no value
PLACEHOLDER   DEMO_API_TOKEN still looks like the example value
NOT-IGNORED   .env           add it to .gitignore before the first commit
exit code 1
```

Project B shows five different kinds of finding from a three-line `.env`. The tool is a **good candidate for a pre-commit hook or a CI step** (core.26, core.29): a failing exit code stops a commit or a pull request that would leave the project in this state. Note what it does **not** check: it cannot know whether a real-looking value is a real secret, and it never prints the values, only the names.

**Try it.** Add a finding `LOOSE-PERMS` that fires on Linux and macOS when `.env` can be read by other users. Which standard-library call gives you the permission bits?

<details><summary>Answer</summary>

`os.stat(path).st_mode` gives the permission bits. `stat.S_IRWXG | stat.S_IRWXO` are the group and other bits, so `if mode & (stat.S_IRWXG | stat.S_IRWXO): findings.append(("LOOSE-PERMS", ".env", "chmod 600 .env"))`. Skip the check on Windows, where the bits do not mean the same (`os.name == "nt"`). This is the same rule `ssh` applies to private keys.

</details>

### 13.3 Project: where does each value come from?

**The goal.** The last question of section 1.5 was "where does `API_URL` come from?". This tool answers it: it merges the layers of section 6 and **remembers which layer set each value**. The secrets are masked, so the report is safe to paste into a bug report.

**The plan.**

1. `resolve(folder, stage, environ, defaults)`: start with the code defaults, apply `.env`, `.env.<stage>`, `.env.local`, then the real environment; for each name keep `(value, source)`.
2. `show(resolved)`: a table sorted by name; names with `TOKEN`, `KEY`, `SECRET` or `PASSWORD` in them are masked.

```python run
SECRET_WORDS = ("TOKEN", "KEY", "SECRET", "PASSWORD")


def resolve(folder, stage, environ, defaults):
    """-> {name: (value, source)}; the strongest layer wins and is named."""
    resolved = {name: (value, "default in code") for name, value in defaults.items()}
    for filename in (".env", f".env.{stage}", ".env.local"):
        path = Path(folder) / filename
        if path.exists():
            for name, value in dotenv_values(path).items():
                if value is not None:
                    resolved[name] = (value, filename)
    for name in list(resolved):                      # the real environment, for names we know about
        if name in environ:
            resolved[name] = (environ[name], "real environment")
    return resolved


def show(resolved):
    width = max(len(name) for name in resolved)
    for name in sorted(resolved):
        value, source = resolved[name]
        if any(word in name for word in SECRET_WORDS):
            value = mask(value)
        print(f"{name:<{width}}  {value:<26} {source}")


where = LAB / "where"
write(".env", """
    DEMO_API_URL=http://localhost:8000
    DEMO_DEBUG=true
    DEMO_DB=dev.sqlite
    DEMO_API_TOKEN=tok-1234567890
""", where)
write(".env.test", "DEMO_DB=:memory:\n", where)
write(".env.local", "DEMO_DEBUG=false\n", where)

resolved = resolve(where, "test",
                   environ={"DEMO_API_URL": "http://staging.internal"},
                   defaults={"DEMO_TIMEOUT": "10", "DEMO_DB": "default.sqlite"})
show(resolved)
```

```text
DEMO_API_TOKEN  **********7890             .env
DEMO_API_URL    http://staging.internal    real environment
DEMO_DB         :memory:                   .env.test
DEMO_DEBUG      false                      .env.local
DEMO_TIMEOUT    10                         default in code
```

Every row now has an answer: the database comes from `.env.test` (it beat the base file *and* the code default), the debug flag from `.env.local`, the URL from the real environment, the timeout from the code. The token is masked, but you can still see **where** it comes from.

Finally the loop is closed: the resolved values feed the `Settings` object of section 7.2, so the program never needs to know about layers.

```python run
as_environ = {name: value for name, (value, source) in resolved.items()}
print(Settings.from_environ(as_environ))
```

```text
Settings(api_url='http://staging.internal', timeout=10, debug=False, hosts=())
```

**Try it.** Print a second table column that shows the value each **weaker** layer had (so you can see what was overruled). What would you change in `resolve`?

<details><summary>Answer</summary>

Keep a **list** of `(value, source)` pairs per name instead of one tuple: `resolved.setdefault(name, []).append((value, filename))`. The strongest entry is the last one (`resolved[name][-1]`), and the earlier entries are exactly "what was overruled". The same tool then also answers trap 11.2 ("my edit is ignored") directly: the real environment shows up as the last entry.

</details>

## Summary

- **Settings and secrets live outside the code**, in the environment (`os.environ`). Every value is **text**; convert it in one place.
- A **`.env` file** is a list of `NAME=value` lines. Quote secrets; ` #` starts a comment; `${NAME}` is replaced in every kind of value (`interpolate=False` switches it off); `NAME` without `=` is `None`, `NAME=` is empty text.
- **`dotenv_values`** reads without side effects (best for settings objects and tests). **`load_dotenv`** copies into `os.environ`, never replaces an existing variable unless `override=True`. It does not raise for a missing file: it returns `False`.
- **Who wins:** command line, then the real environment, then `.env`, then defaults in code. A stale shell variable is the usual reason that "my edit is ignored".
- **Where it looks:** a relative path means "from where I was launched"; no argument means "from the calling script's folder upward" (`find_dotenv`, `usecwd=True` for the current folder).
- **Fail early:** read once into a `Settings` object, treat empty as missing, report all problems together, hide secrets with `repr=False` and `mask`.
- **Keep secrets out of Git:** `.env` ignored (and **before the first commit**), `.env.example` committed, `git status --short` before every commit, `git check-ignore -v` to ask why. A leaked secret is **revoked first**, cleaned from history later.
- **Write and inspect** with `set_key`, `get_key`, `unset_key` and the `dotenv` tool (`list`, `get`, `set`, `unset`, `run`).

## Checklist

Tick each one only when you can do it **without looking**.

- [ ] I can say what an environment variable is and why its value is always a string.
- [ ] I can write a `.env` file with a comment, a quoted value, an empty value and a `${NAME}` reference, and say what each becomes.
- [ ] I can explain when ` #` cuts a value and how to prevent it.
- [ ] I can explain the difference between `dotenv_values` and `load_dotenv`, and choose between them.
- [ ] I can say which value wins when a name is in the shell **and** in `.env`, and how `override` changes it.
- [ ] I can say where `load_dotenv()` and `load_dotenv(".env")` look for the file, and how to load a file next to my script from any folder.
- [ ] I can merge `.env`, `.env.<stage>`, `.env.local` and the real environment in a chosen order.
- [ ] I can convert text to int, bool and list safely, and make a missing or empty required setting fail with a clear message.
- [ ] I can set up `.env`, `.env.example` and `.gitignore`, and prove with Git that `.env` is ignored.
- [ ] I can list, in order, what to do when a secret was committed.
- [ ] I can change a key from Python (`set_key`) and from the shell (`dotenv set`), and run a program with a file's variables (`dotenv run`).
- [ ] I can say when a `.env` file is **not** the right tool.

## Further reading

- The project page of python-dotenv (github.com/theskumar/python-dotenv): the README is the documentation, and its changelog shows what changed between versions.
- *The Twelve-Factor App*, factor III "Config" (12factor.net/config): the short essay behind "configuration belongs in the environment".
- **pydantic-settings**: a popular next step that reads the environment and `.env` into typed settings classes with validation, the same idea as the `Settings` class of section 7.2 with more built in.
- core.13 (environments), core.27 (Git in depth), core.26 (pre-commit: run `envcheck` or a secret scanner before each commit), core.29 (GitHub Actions: how CI gets its secrets), swe.07 (auth and security) and swe.09 (deployment: where real variables are set).
- The next module of this track, lib.03, adds another library; each library chapter works alone.
