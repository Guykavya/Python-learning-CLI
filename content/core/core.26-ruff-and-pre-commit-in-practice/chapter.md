# Chapter 26: Ruff and pre-commit in practice

In core.20 you met the names: a **linter** finds suspicious code, a **formatter** lays code out in one agreed style, and a **hook** can run them before every commit. Knowing the names does not make your code clean. This chapter is the hands-on side. You install **Ruff**, run it on a deliberately messy file, read what it says, configure it, let it fix what is safe, silence what must stay, adopt it in an old project without drowning in changes, and finally make `git commit` **refuse** bad code with **pre-commit**.

By the end of this chapter you reach three outcomes:

- You can **configure Ruff for a uv project and fix real violations**.
- You can **explain why the formatter runs last and what a safe fix is**.
- You can **set up a pre-commit hook that blocks a bad commit**.

Along the way you will answer these questions:

- What is the difference between `ruff check` and `ruff format`, and what does each one change?
- How do I read a rule code such as `F401` or `E711`, and where do I look up what it means?
- What do `select`, `ignore`, `line-length` and `per-file-ignores` do, and which rule wins when two disagree?
- What is a **safe** fix, what is an **unsafe** fix, and why does the difference matter?
- When is `# noqa` the right answer, and when is it a way of hiding a problem?
- How do I turn Ruff on in a project that has two thousand violations without a flood of changes?
- What does pre-commit run, when, and on which files?

Prerequisites: core.20 (code quality, where Ruff and pre-commit are introduced by name), core.25 (uv), and a little git (core.01 section 7).

## How to use this chapter

- Work in a **scratch folder**, never inside a project you care about: several commands in this chapter **change files** (`--fix`, `format`, `--add-noqa`).
- **Every output below was captured by really running the commands** with **Ruff 0.17.6**, **uv 0.13.12** and **pre-commit 4.7.0** on Linux, with network access. The Python blocks were run by the chapter tools like in every other chapter.
- **Machine-specific values** are labelled: paths (shown as `/home/you/lab/...`), version numbers, timings, and git commit hashes.
- Ruff changes quickly. New rules appear, defaults change, and wording moves. The **ideas** in this chapter (select and ignore, safe and unsafe fixes, noqa, hooks) are stable. When your output differs in wording, trust your own tool and read `ruff --help`.
- The tests of this module's problems **model** these tools in pure Python (reading settings, matching rule prefixes, parsing `noqa`, a tiny linter). They never run Ruff or git. The real tools appear here and in two lab problems.
- Where a block says "Predict the output", decide first, then open the hidden answer.

## Table of contents

1. [Linter versus formatter](#1-linter-versus-formatter)
2. [Install and run Ruff with uv](#2-install-and-run-ruff-with-uv)
3. [Reading a rule code and a violation](#3-reading-a-rule-code-and-a-violation)
4. [Configuring Ruff in pyproject.toml](#4-configuring-ruff-in-pyprojecttoml)
5. [Fixes and the formatter](#5-fixes-and-the-formatter)
6. [noqa and per-file ignores](#6-noqa-and-per-file-ignores)
7. [Adopting Ruff in an old project](#7-adopting-ruff-in-an-old-project)
8. [pre-commit: hooks that block a bad commit](#8-pre-commit-hooks-that-block-a-bad-commit)
9. [Common traps](#9-common-traps)
10. [Project: a tiny linter](#10-project-a-tiny-linter)
11. [Summary](#summary)

## 1. Linter versus formatter

Two jobs, two commands, often confused:

| | **Linter** (`ruff check`) | **Formatter** (`ruff format`) |
|---|---|---|
| Question it answers | "Is this code **probably wrong or risky**?" | "Is this code **laid out** the agreed way?" |
| Finds | unused imports, `== None`, mutable default arguments, undefined names | spacing, quotes, line wrapping, trailing commas |
| Changes the **meaning** of the code? | its fixes sometimes can (section 5) | **never**: the program means the same |
| Has opinions about | correctness, safety, old-fashioned syntax | appearance only |
| Configured by | a list of **rules** you switch on and off | almost nothing: it is meant to end the argument |

An unused import is a **lint** finding: it might mean a forgotten line of code. `tax = 0.2` written as `tax = 0.2 ` or a print call wrapped over three lines is a **format** matter: nobody's program is wrong, the code is just inconsistent.

Why both, in one tool? Before Ruff, a Python project usually needed several programs: a linter (Flake8 and its plugins), an import sorter (isort), a formatter (Black), a syntax upgrader (pyupgrade). Each had its own configuration and its own speed. **Ruff** is one program, written in Rust (core.30), that does the work of all of them. It is fast enough to run on every save and on every commit, which is what makes the **hook** idea of section 8 practical.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw a messy Python file on the left with three problems marked in different colours: an unused 'import os' (red, labelled LINT), 'if x == None' (red, labelled LINT), and 'def f(a,b ):' with odd spacing (blue, labelled FORMAT). In the middle, two machines: 'ruff check' pointing at the red items and printing messages, and 'ruff format' pointing at the blue item and rewriting it silently. On the right, the cleaned file, with a note under the red fixes: 'may change meaning, so review' and under the blue fix: 'never changes meaning'."

## 2. Install and run Ruff with uv

### 2.1 Two ways to get Ruff

You learned both in core.25. For a **project**, Ruff is a development dependency, so the whole team gets the same version from the lock file:

```bash
uv add --dev ruff
```

```text
Using CPython 3.11.18
Creating virtual environment at: .venv
Resolved 2 packages in 75ms
Installed 1 package in 34ms
 + ruff==0.17.6
```

(Machine-specific: the version.) For a **one-off** look at a folder that is not a project of yours, run it without installing anything:

```bash
uvx ruff --version
```

```text
ruff 0.17.6
```

In a project, call it through `uv run` (so that the project's version is used): `uv run ruff check`, `uv run ruff format`. Without `uv run` the command `ruff` is not on your `PATH` unless you installed it as a tool (`uv tool install ruff`).

### 2.2 A messy file

All the examples use this file, `app.py`. It is made of problems on purpose: two shapes of import mess, an unused variable, a mutable default argument, a comparison to `None`, trailing spaces, an overlong line, and old-fashioned class syntax.

```python
import sys
import os
from collections import *
import json, re


def total(prices, tax = 0.2, seen=[]):
    result = 0   
    unused = 5
    for p in prices:
        if p == None:
            continue
        result = result + p * (1 + tax)
    print("The grand total for this basket of products, including all taxes and fees, is: " + str(result))
    return result


class Basket(object):
    def __init__(self, items):
        self.items = items

    def names(self):
        return ["%s" % i for i in self.items]
```

(Line 8 ends with three trailing spaces that you cannot see: `result = 0   `. Line 7 has odd spacing around `=` in `tax = 0.2`.)

### 2.3 The first run

```bash
uv run ruff check --output-format concise app.py
```

```text
app.py:1:1: I001 [*] Import block is un-sorted or un-formatted
app.py:1:8: F401 [*] `sys` imported but unused
app.py:2:8: F401 [*] `os` imported but unused
app.py:4:8: F401 [*] `json` imported but unused
app.py:4:14: F401 [*] `re` imported but unused
app.py:7:35: B006 Do not use mutable data structures for argument defaults
app.py:9:5: F841 Local variable `unused` is assigned to but never used
app.py:18:14: UP004 [*] Class `Basket` inherits from `object`
app.py:23:17: UP031 Use format specifiers instead of percent format
Found 9 errors.
[*] 6 fixable with `--fix` (3 unsafe fixes available with `--fix --unsafe-fixes`).
```

`--output-format concise` prints one line per finding. The exit code is `1` when there are findings (and `0` when the code is clean): that is what lets a script or a hook **fail** on bad code.

Look carefully: this run reported `F401`, `I001`, `B006`, `F841`, `UP004` and `UP031`, but it did **not** report the overlong line, the trailing spaces, or `== None`, which are obviously there. Which rules run **by default** is a decision of the Ruff version. On the version used here, `ruff check --show-settings --isolated` lists **407** rules as enabled by default, from many families, and none of `E501`, `W291`, `E711` or `F403` is among them. (That count is machine-specific and changes between versions.)

The lesson is the first rule of this chapter: **do not rely on the default list.** Write down which rules you want (section 4), so that a Ruff update cannot change the meaning of "clean" under your feet.

## 3. Reading a rule code and a violation

### 3.1 The anatomy

Ask for one rule, in the full output format:

```bash
uv run ruff check --select E711 app.py
```

```text
E711 Comparison to `None` should be `cond is None`
  --> app.py:11:17
   |
 9 |     unused = 5
10 |     for p in prices:
11 |         if p == None:
   |                 ^^^^
12 |             continue
13 |         result = result + p * (1 + tax)
   |
help: Replace with `cond is None`
   |
10 |     for p in prices:
   -         if p == None:
11 +         if p is None:
12 |             continue
   |
note: This is an unsafe fix and may change runtime behavior

Found 1 error.
1 unsafe fix available with `--fix --unsafe-fixes`.
```

Read it from the top:

1. **`E711`** is the **rule code**: a prefix of letters (`E`) and a number (`711`). `E711` is "comparison to None".
2. The headline is a short sentence of what is wrong: "Comparison to `None` should be `cond is None`".
3. **`--> app.py:11:17`** is the place: file, **line 11, column 17** (columns count from 1).
4. The code excerpt marks the exact characters with `^^^^`.
5. **`help:`** shows what the **fix** would do, as a small diff.
6. **`note: This is an unsafe fix`** is the warning of section 5: this fix may change what the program does.
7. The summary says how many findings, and how many have fixes that Ruff will apply only if you ask for **unsafe fixes**.

A `[*]` next to a code in the concise output (as in `F401 [*]`) means "Ruff has an automatic fix for this one".

### 3.2 Where to look up a rule

You never need to guess what a code means: ask Ruff.

```bash
uv run ruff rule E711
```

```text
[none-comparison (E711)]

Derived from the **pycodestyle** linter.

Fix is always available.

[What it does]
Checks for comparisons to `None` which are not using the `is` operator.

[Why is this bad?]
According to [PEP 8], "Comparisons to singletons like None should always be done with
`is` or `is not`, never the equality operators."

[Example]
if arg != None:
    pass
if None == arg:
    pass

Use instead:
if arg is not None:
    pass

[Fix safety]

This rule's fix is marked as unsafe, as it may alter runtime behavior when
used with libraries that override the `==`/`__eq__` or `!=`/`__ne__` operators.
In these cases, `is`/`is not` may not be equivalent to `==`/`!=`. For more
information, see [this issue].

[PEP 8]: https://peps.python.org/pep-0008/#programming-recommendations
[this issue]: https://github.com/astral-sh/ruff/issues/4560
```

(The output is Markdown; the headings are shown here in square brackets and its code fences are left out.) Every rule has a page like this one: what it does, **why it is bad**, an example, and (at the bottom) the **fix safety**. This is the most useful command in the chapter: when a message surprises you, run `ruff rule CODE` before you search the web.

### 3.3 Rule families

The letters at the start of a code name the **family**, which is the old tool the rule came from. A few you will meet constantly:

| Prefix | Family | Typical findings |
|---|---|---|
| `E` | pycodestyle errors | `E501` line too long, `E711` comparison to `None`, `E401` several imports on one line |
| `W` | pycodestyle warnings | `W291` trailing whitespace |
| `F` | Pyflakes | `F401` unused import, `F841` unused variable, `F403` star import |
| `I` | isort | `I001` imports not sorted |
| `B` | flake8-bugbear | `B006` mutable default argument |
| `UP` | pyupgrade | `UP004` useless `object` base class, `UP031` percent formatting |

Splitting a code into its letters and its number takes one regular expression (core.18):

```python run
import re

for code in ["E501", "F401", "UP031", "I001"]:
    letters, number = re.match(r"([A-Z]+)(\d+)$", code).groups()
    print(f"{code:6s} prefix {letters:3s} number {number}")
```
```text
E501   prefix E   number 501
F401   prefix F   number 401
UP031  prefix UP  number 031
I001   prefix I   number 001
```

A **prefix** is also how you select many rules at once: `"E"` means all rules whose code starts with `E`, and `"E5"` means `E501`, `E502` and so on. Section 4 uses this.

### 3.4 Counting findings

When a file or a project has many findings, count them by rule before you read them one by one:

```bash
uv run ruff check --select E,F,W,I,B,UP --statistics app.py
```

```text
4	F401 	[*] unused-import
1	E501 	[ ] line-too-long
1	E401 	[*] multiple-imports-on-one-line
1	B006 	[ ] mutable-argument-default
1	E711 	[ ] none-comparison
1	UP031	[ ] printf-string-formatting
1	W291 	[*] trailing-whitespace
1	F403 	[ ] undefined-local-with-import-star
1	I001 	[*] unsorted-imports
1	F841 	[ ] unused-variable
1	UP004	[*] useless-object-inheritance
Found 14 errors.
[*] 8 fixable with `--fix` (4 unsafe fixes available with `--fix --unsafe-fixes`).
```

The columns are: how many, the code, `[*]` if there is an automatic fix, and the rule's name. Four unused imports, and one of each of ten other rules. This table is the planning tool of section 7.

> **Predict the output.** Looking at the table, how many findings could `--fix` repair **without** `--unsafe-fixes`? Use the line "fixable" in the summary and the `[*]` marks.

<details><summary>Answer</summary>

The summary says `8 fixable with --fix (4 unsafe fixes available...)`. Counting the `[*]` marks gives the same: 4 `F401`, 1 `E401`, 1 `W291`, 1 `I001`, 1 `UP004` = **8**. The other **6** findings have no automatic fix at all (`E501`, `F403`, `F841`, `B006`, `E711`, `UP031`). Four of the six have an *unsafe* fix (`F841`, `B006`, `E711`, `UP031`); `E501` and `F403` have none.

</details>

## 4. Configuring Ruff in pyproject.toml

### 4.1 The settings you need

Ruff reads its settings from `pyproject.toml` (or from a `ruff.toml` file with the same keys, without the `tool.ruff` prefix). There are two tables you need: `[tool.ruff]` for general settings and `[tool.ruff.lint]` for the linter's rules.

```bash
cat pyproject.toml
```

```text
[project]
name = "lintlab"
version = "0.1.0"
description = "Add your description here"
readme = "README.md"
requires-python = ">=3.11"
dependencies = []

[dependency-groups]
dev = [
    "ruff>=0.17.6",
]

[tool.ruff]
line-length = 88

[tool.ruff.lint]
select = ["E", "F", "W", "I", "B", "UP"]
ignore = ["E501"]

[tool.ruff.lint.per-file-ignores]
"__init__.py" = ["F401"]
```

(The first two tables are the uv project from core.25; the dev group came from `uv add --dev ruff`. The rest was added by hand.) Setting by setting:

| Key | Meaning |
|---|---|
| `line-length = 88` | the limit used by rule `E501` **and** by the formatter when it wraps lines; 88 is the default |
| `select = [...]` | the rules to switch **on**, as full codes or prefixes: `"E"`, `"F401"`, `"UP"` |
| `ignore = [...]` | rules to switch **off** again, even though a `select` prefix covers them |
| `extend-select = [...]` | rules to add **on top of** the default list (instead of replacing it) |
| `per-file-ignores` | rules to switch off only for files that match a pattern |

Why write `select` out? Section 2.3 showed the reason: it makes the meaning of "clean" **yours** and stable.

You can read the same settings from Python with `tomllib` (core.25 section 4.3). Missing keys fall back to the defaults, which is how Ruff itself behaves for `line-length`:

```python run
import tomllib

text = """
[tool.ruff]
line-length = 100

[tool.ruff.lint]
select = ["E", "F"]
"""
ruff = tomllib.loads(text).get("tool", {}).get("ruff", {})
lint = ruff.get("lint", {})
print("line-length:", ruff.get("line-length", 88))
print("select     :", lint.get("select", []))
print("ignore     :", lint.get("ignore", []))
```
```text
line-length: 100
select     : ['E', 'F']
ignore     : []
```

The file has no `ignore`, so the code uses the empty list. The chain of `.get(..., {})` is what keeps it from crashing when a table is missing entirely.

### 4.2 Run with the configuration

```bash
uv run ruff check --output-format concise app.py
```

```text
app.py:1:1: I001 [*] Import block is un-sorted or un-formatted
app.py:1:8: F401 [*] `sys` imported but unused
app.py:2:8: F401 [*] `os` imported but unused
app.py:3:1: F403 `from collections import *` used; unable to detect undefined names
app.py:4:1: E401 [*] Multiple imports on one line
app.py:4:8: F401 [*] `json` imported but unused
app.py:4:14: F401 [*] `re` imported but unused
app.py:7:35: B006 Do not use mutable data structures for argument defaults
app.py:8:15: W291 [*] Trailing whitespace
app.py:9:5: F841 Local variable `unused` is assigned to but never used
app.py:11:17: E711 Comparison to `None` should be `cond is None`
app.py:18:14: UP004 [*] Class `Basket` inherits from `object`
app.py:23:17: UP031 Use format specifiers instead of percent format
Found 13 errors.
[*] 8 fixable with `--fix` (4 unsafe fixes available with `--fix --unsafe-fixes`).
```

Compared with section 3.4: `E501` is gone (we put it in `ignore`), and everything else selected is still there: 13 findings. Ruff finds the settings by looking for the **closest** `pyproject.toml` or `ruff.toml` above the file you check. To run **without** any configuration file (for example, to see the defaults), use `--isolated`.

### 4.3 When select and ignore overlap

Take `select = ["E"]` and `ignore = ["E501"]`: obviously the second removes one rule from the first. But what if the prefixes are reversed, `select = ["E501"]` and `ignore = ["E"]`? Ruff's rule: **the most specific (longest) matching prefix wins; on a tie, `ignore` wins.** We checked this on the sample file of section 10, asking each pair for the rules `E501`, `W291`, `E711` and `F401`:

| `--select` | `--ignore` | Which of those rules ran |
|---|---|---|
| `E` | `E501` | `E711` only (`E501` removed) |
| `E501` | `E` | `E501` only (the longer prefix wins) |
| `E5` | `E501` | none (the longer `E501` ignore wins) |
| `E50` | `E5` | `E501` (`E50` is longer than `E5`) |

The third row confirms the rule from the other side: `E501` is more specific than `E5`, so the ignore wins. The problems of this module ask you to implement exactly this rule.

### 4.4 Per-file ignores

Some rules are right for most files and wrong for a few. In an `__init__.py` file, `from .core import total` is often an unused import **on purpose**: it re-exports a name for users of the package. Test it:

```bash
uv run ruff check --output-format concise shop
```

```text
All checks passed!
```

With the `per-file-ignores` entry `"__init__.py" = ["F401"]`, the package is clean. The same run with the entry switched off:

```bash
uv run ruff check --output-format concise --config 'lint.per-file-ignores={}' shop
```

```text
shop/__init__.py:1:19: F401 `.core.total` imported but unused; consider removing, adding to `__all__`, or using a redundant alias
Found 1 error.
```

The message even tells you the three ways out: remove the import, add it to `__all__`, or use a redundant alias. Patterns are paths: `"tests/**" = ["E501"]` would relax a rule for the test folder only.

> **Try it.** You want the rules `E`, `F` and `I`, but you do **not** want `E501` to be checked in your `tests` folder, while the rest of the project keeps it. Write the two settings.

<details><summary>Answer</summary>

```toml
[tool.ruff.lint]
select = ["E", "F", "I"]

[tool.ruff.lint.per-file-ignores]
"tests/**" = ["E501"]
```

`select` keeps `E501` on everywhere, and the per-file entry turns it off only for paths that match `tests/**`. Do **not** put `E501` in the global `ignore`: that would switch it off for everyone.

</details>

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw the rule numbers of the E family as a tree: root 'E', branch 'E5', leaf 'E501'; next to it 'E7' with leaf 'E711'. Show two lists, 'select' on the left and 'ignore' on the right, each as arrows pointing at tree nodes. Run four scenarios as separate small trees where the node that wins is shaded: select E / ignore E501 (E501 removed, E711 stays); select E501 / ignore E (E501 stays because its arrow is longer); select E5 / ignore E501 (nothing stays). Label the rule: 'the longest prefix wins; on a tie, ignore wins'."

## 5. Fixes and the formatter

### 5.1 What `--fix` does

Many rules come with an automatic repair. First **look** at what it would do, with `--diff`, which changes nothing:

```bash
uv run ruff check --fix --diff app.py
```

```text
--- app.py
+++ app.py
@@ -1,11 +1,8 @@
-import sys
-import os
 from collections import *
-import json, re
 
 
 def total(prices, tax = 0.2, seen=[]):
-    result = 0   
+    result = 0
     unused = 5
     for p in prices:
         if p == None:
@@ -15,7 +12,7 @@
     return result
 
 
-class Basket(object):
+class Basket:
     def __init__(self, items):
         self.items = items
 

Would fix 8 errors (4 additional fixes available with `--unsafe-fixes`).
```

Then apply it:

```bash
uv run ruff check --fix --output-format concise app.py
cat app.py
```

```text
app.py:1:1: F403 `from collections import *` used; unable to detect undefined names
app.py:4:35: B006 Do not use mutable data structures for argument defaults
app.py:6:5: F841 Local variable `unused` is assigned to but never used
app.py:8:17: E711 Comparison to `None` should be `cond is None`
app.py:20:17: UP031 Use format specifiers instead of percent format
Found 13 errors (8 fixed, 5 remaining).
4 unsafe fixes available with `--fix --unsafe-fixes`.
```

```python
from collections import *


def total(prices, tax = 0.2, seen=[]):
    result = 0
    unused = 5
    for p in prices:
        if p == None:
            continue
        result = result + p * (1 + tax)
    print("The grand total for this basket of products, including all taxes and fees, is: " + str(result))
    return result


class Basket:
    def __init__(self, items):
        self.items = items

    def names(self):
        return ["%s" % i for i in self.items]
```

The four unused imports are gone, the trailing spaces are gone, and `class Basket(object)` is now `class Basket:`. The result is a **safe** repair: for each of these, the program means exactly the same thing afterwards. Five findings remain, and they are the ones that need **you**: the star import (`F403`) has no fix at all, because Ruff cannot know which names you meant to import.

Look at what is **not** repaired: the code is still full of odd spacing (`tax = 0.2`), and the long `print` line is still long. That is the formatter's job.

### 5.2 Safe and unsafe fixes

Ruff marks every fix as either **safe** or **unsafe**:

| | Safe fix | Unsafe fix |
|---|---|---|
| Meaning | cannot change what the program does | **might** change what the program does |
| Applied by `--fix` | yes | **no**: only with `--unsafe-fixes` |
| Example here | removing an unused import, trailing spaces | `== None` to `is None`, mutable default, unused variable |

The word "might" matters. Look at the four unsafe fixes of this file as a diff:

```bash
uv run ruff check --fix --unsafe-fixes --diff app.py
```

```text
--- app.py
+++ app.py
@@ -1,11 +1,12 @@
 from collections import *
 
 
-def total(prices, tax = 0.2, seen=[]):
+def total(prices, tax = 0.2, seen=None):
+    if seen is None:
+        seen = []
     result = 0
-    unused = 5
     for p in prices:
-        if p == None:
+        if p is None:
             continue
         result = result + p * (1 + tax)
     print("The grand total for this basket of products, including all taxes and fees, is: " + str(result))
@@ -17,4 +18,4 @@
         self.items = items
 
     def names(self):
-        return ["%s" % i for i in self.items]
+        return [f"{i}" for i in self.items]

Would fix 5 errors.
```

Three of them look harmless and one is **not**:

- `p == None` to `p is None`: the same, **unless** the type of `p` defines its own `==` (an object that compares equal to `None`, as some array and data-frame types do). Then the two lines mean different things. This is exactly what `ruff rule E711` says in its "Fix safety" paragraph.
- `unused = 5` removed: the same, **unless** the right-hand side had a side effect (a function call) that you needed. Here it is a plain number, so it is fine, but Ruff cannot always tell.
- `"%s" % i` to `f"{i}"`: the same here; formatting rules can differ for some types.
- `seen=[]` to `seen=None` plus `if seen is None: seen = []`: this one **changes the behaviour on purpose**. The old code had a bug (one shared list for every call). The new code gives each call its own list. That is almost certainly what you wanted, but it is a change in behaviour, and only you can say.

This is why unsafe fixes are off by default, and why you should **read the diff** before accepting them. Apply them when you have looked:

```bash
uv run ruff check --fix --unsafe-fixes --output-format concise app.py
cat app.py
```

```text
app.py:1:1: F403 `from collections import *` used; unable to detect undefined names
Found 6 errors (5 fixed, 1 remaining).
```

```python
from collections import *


def total(prices, tax = 0.2, seen=None):
    if seen is None:
        seen = []
    result = 0
    for p in prices:
        if p is None:
            continue
        result = result + p * (1 + tax)
    print("The grand total for this basket of products, including all taxes and fees, is: " + str(result))
    return result


class Basket:
    def __init__(self, items):
        self.items = items

    def names(self):
        return [f"{i}" for i in self.items]
```

One finding is left, `F403`, and it needs a human: replace `from collections import *` by the names you really use.

### 5.3 The formatter, last

The formatter has no rules to select. It rewrites the file into one style. Check first, then look, then apply:

```bash
uv run ruff format --check app.py
```

```text
unformatted: File would be reformatted
  --> app.py:4:22
   |
3  |
   - def total(prices, tax = 0.2, seen=None):
4  + def total(prices, tax=0.2, seen=None):
5  |     if seen is None:
--------------------------------------------------------------------------------
11 |         result = result + p * (1 + tax)
   -     print("The grand total for this basket of products, including all taxes and fees, is: " + str(result))
12 +     print(
13 +         "The grand total for this basket of products, including all taxes and fees, is: "
14 +         + str(result)
15 +     )
16 |     return result
   |

1 file would be reformatted
```

```bash
uv run ruff format app.py
cat app.py
```

```text
1 file reformatted
```

```python
from collections import *


def total(prices, tax=0.2, seen=None):
    if seen is None:
        seen = []
    result = 0
    for p in prices:
        if p is None:
            continue
        result = result + p * (1 + tax)
    print(
        "The grand total for this basket of products, including all taxes and fees, is: "
        + str(result)
    )
    return result


class Basket:
    def __init__(self, items):
        self.items = items

    def names(self):
        return [f"{i}" for i in self.items]
```

The spaces around `=` in the default argument are gone (`tax=0.2`), and the long `print` call was split over several lines at the point where it exceeded 88 characters. Compare it with the lint-fixed version above: same program, one consistent look. A `--check` run does not change anything and gives exit code `1` when a file would be changed; it is the form used in CI (core.29) and in hooks.

### 5.4 Why the formatter runs last

The order is **lint fixes first, formatter last**. There are two reasons.

1. **Fixes can leave the layout uneven.** A fix removes an import, adds an `if`, or rewrites an expression, and the result may not follow the style (we saw `tax = 0.2` survive every fix). Running the formatter **after** the fixes tidies what they touched. If you formatted first and then applied fixes, the fixes could undo the layout and you would have to format again.
2. **The formatter must have the last word.** In a project where a hook or CI checks `ruff format --check`, the check passes only if the **last** tool that touched the file was the formatter. A pipeline that formats and then lints with `--fix` can fail its own formatting check.

So the habit is two commands, always in this order:

```bash
uv run ruff check --fix
uv run ruff format
```

(Some lint rules also **conflict** with the formatter, for example rules about quotes and about trailing commas. The Ruff documentation lists them and the tool warns when you enable a conflicting one. Prefer the formatter's choice and leave those rules off.)

> **Predict the output.** You run `ruff format` on a file, then `ruff check --fix` removes an unused import that sat between two blank lines. Is `ruff format --check` guaranteed to pass afterwards?

<details><summary>Answer</summary>

**No.** The removal can leave an extra blank line or an uneven layout that the formatter would change, so `ruff format --check` may fail. This is the point of the order "fix, then format": the formatter must touch the file **after** everything that edits it.

</details>

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw a conveyor belt with three stations and a file moving left to right. Station 1 'ruff check --fix (safe fixes)' removes unused imports and trailing spaces; show small red scraps falling. Station 2 'review the unsafe fixes' with a magnifying glass and a person at a desk, a stamp saying 'I read the diff'. Station 3 'ruff format' smooths the file with a roller. At the end, a green check 'ruff check passes, ruff format --check passes'. Then show the reverse order with a red cross: format first, then fix, and the file comes out with a dent."

## 6. noqa and per-file ignores

### 6.1 A comment that silences one line

Sometimes a finding is **correct** and you still want the code as it is: a long string that must match a log line exactly, an import that exists for its side effect. For this one line, you add a **`# noqa`** comment ("no quality assurance").

```python
import os  # noqa: F401
import sys

MESSAGE = "This message is intentionally long, because a test compares it with a log line of the same text"
SAME_MESSAGE = "This message is intentionally long, because a test compares it with a log line of the same text"  # noqa: E501
PORT = 8080  # noqa: E501
value = 3  # noqa
URL = "https://docs.example.com/a/very/long/path/that/goes/on/and/on/and/on/and/on/forever/index.html"
```

Run the check on this file (the same configuration as before, but with `E501` switched on again):

```bash
uv run ruff check --output-format concise links.py
```

```text
links.py:2:8: F401 [*] `sys` imported but unused
links.py:4:89: E501 Line too long (107 > 88)
Found 2 errors.
[*] 1 fixable with `--fix`.
```

Read the result against the file:

- Line 1 (`import os  # noqa: F401`) is silent: its `F401` is suppressed.
- Line 2 (`import sys`) is reported: it is unused and has no comment.
- Line 4 (`MESSAGE = ...`) is reported as `E501`.
- Line 5 has the **same** long string, but its comment `# noqa: E501` silences it.
- Line 6 and 7 have comments, but no finding to suppress.
- Line 8 (`URL = "https://..."`) is 102 characters long and **not** reported. This is not a mistake: `E501` has exceptions, and one is "ignores lines that end with a URL, as long as the URL starts before the line-length threshold" (see `ruff rule E501`; a line that is a single unbroken word, a trailing pragma comment and license notices are the other exceptions).

### 6.2 What counts as a noqa comment

A `noqa` comment has two forms: **blanket** (`# noqa`, silences every rule on that line) and **specific** (`# noqa: E501`, or several codes: `# noqa: E501, F401`). We tried thirteen spellings of a long line, and recorded whether Ruff still reported `E501`:

| Spelling after the code | Silences `E501`? |
|---|---|
| `# noqa: E501` | yes |
| `# NOQA: E501` (upper case) | yes |
| `#noqa: E501` (no space after `#`) | yes |
| `# noqa:E501` (no space after the colon) | yes |
| `# noqa : E501` (space before the colon) | yes |
| `# noqa: E501, F401` | yes |
| `# noqa: F401 E501` (spaces, no comma) | yes |
| `# noqa: E501 because the text is the log line` (words after) | yes |
| `# noqa` (blanket) | yes |
| `# noqa: F401` (a different code) | **no** |
| `# explain; noqa: E501` (noqa not at the start of the comment) | **no** |
| `# noqa: e501` (lower-case code) | **no**, and Ruff prints a warning: `Invalid # noqa directive ... expected a comma-separated list of codes` |
| `"... # noqa ..."` inside a **string** | **no**: it is not a comment |

Two lessons in this table. First, a **typo in a code is silent failure** of the suppression (the lower-case one gives you at least a warning). Second, a `# noqa` that is not at the **start** of its comment does nothing, so put it first and the explanation after it.

### 6.3 Blanket noqa is a smell

A blanket `# noqa` hides every rule on the line, including ones that you add to the configuration next year. Prefer the specific form with the code, and a short reason:

```python
value = compute()  # noqa: E501  (the URL must match the server log exactly)
```

Better still, find out when a `noqa` has become **useless**. The rule `RUF100` reports comments that suppress nothing:

```bash
uv run ruff check --select F,E,RUF100 --output-format concise links.py
```

```text
links.py:2:8: F401 [*] `sys` imported but unused
links.py:4:89: E501 Line too long (107 > 88)
links.py:6:14: RUF100 [*] Unused `noqa` directive (unused: `E501`)
links.py:7:12: RUF100 [*] Unused blanket `noqa` directive
Found 4 errors.
[*] 3 fixable with `--fix`.
```

Lines 6 and 7 carry `noqa` comments with nothing to suppress, and RUF100 says so (the **blanket** one on line 7 is called out separately). It also has a fix that removes them: `--fix` repaired three things here (the unused `import sys` and the two useless comments), leaving only the real `E501`:

```bash
uv run ruff check --select F,E,RUF100 --fix --output-format concise links.py
```

```text
links.py:3:89: E501 Line too long (107 > 88)
Found 4 errors (3 fixed, 1 remaining).
```

### 6.4 Writing the comments for you

If you already have a pile of findings, Ruff can write the `noqa` comments itself:

```bash
uv run ruff check --add-noqa links.py
```

```text
Added 2 noqa directives.
```

It added a specific `# noqa: F401` to `import sys` and a `# noqa: E501` to line 4. This is **not** a fix: it is a way to say "I know about every existing finding, silence them, and stop me on new ones". That is the key tool of the next section. The file after the command:

```python
import os  # noqa: F401
import sys  # noqa: F401

MESSAGE = "This message is intentionally long, because a test compares it with a log line of the same text"  # noqa: E501
SAME_MESSAGE = "This message is intentionally long, because a test compares it with a log line of the same text"  # noqa: E501
PORT = 8080  # noqa: E501
value = 3  # noqa
URL = "https://docs.example.com/a/very/long/path/that/goes/on/and/on/and/on/and/on/forever/index.html"
```

### 6.5 A whole file, and per-file ignores

A comment `# ruff: noqa: F401` on a line **by itself** silences that rule for the **whole file**. For a group of files (all of `tests/`, all `__init__.py`), the configuration's `per-file-ignores` (section 4.4) is the cleaner tool: one line in one place, not a comment in every file.

| Silence a rule for... | Use |
|---|---|
| one line | `# noqa: CODE` at the end of the line |
| one file | `# ruff: noqa: CODE` on its own line |
| a kind of file | `per-file-ignores` in `pyproject.toml` |
| the whole project | `ignore` in `pyproject.toml` |

Pick the **smallest** scope that solves the problem.

> **Try it.** Your teammate writes `x = fetch()  # noqa E501` (no colon). What does Ruff do with it, and what would you say in review?

<details><summary>Answer</summary>

Without the colon the comment is not the specific form, so you cannot count on it silencing only `E501`: a `noqa` followed by words is easy to misread as a blanket silence or as a typo. In review, ask for the exact form `# noqa: E501`, plus a short reason after it. Then run `ruff check --select RUF100` from time to time: it reports `noqa` comments that no longer suppress anything.

</details>

## 7. Adopting Ruff in an old project

You join a project with 40 files, no linter, and no one has looked at style for years. Turning Ruff on gives you hundreds of findings in one go. If you fix all of them in one commit, you will touch every file, your colleagues will fight conflicts for a week, and `git blame` will say "reformatted" for every line. The safe way is **staged**.

### 7.1 Step by step

1. **Format everything, in a commit of its own.** `ruff format` changes layout only, never meaning. A pure formatting commit is easy to review (you check one thing: no behaviour change) and easy to skip when you look through history later.
2. **Then sort the imports, in another commit.** `ruff check --select I --fix` is a safe, mechanical fix with a single rule.
3. **Count the rest.** Use `--statistics` (section 3.4) with the rules you would like:

```bash
uv run ruff check --select E,F,W,I,B,UP --statistics old.py
```

```text
4	F401 	[*] unused-import
1	E501 	[ ] line-too-long
1	E401 	[*] multiple-imports-on-one-line
1	B006 	[ ] mutable-argument-default
1	E711 	[ ] none-comparison
1	UP031	[ ] printf-string-formatting
1	W291 	[*] trailing-whitespace
1	F403 	[ ] undefined-local-with-import-star
1	I001 	[*] unsorted-imports
1	F841 	[ ] unused-variable
1	UP004	[*] useless-object-inheritance
Found 14 errors.
[*] 8 fixable with `--fix` (4 unsafe fixes available with `--fix --unsafe-fixes`).
```

4. **Baseline what is left with `--add-noqa`.** This writes a specific `noqa` comment for every existing finding:

```bash
uv run ruff check --select E,F,W,I,B,UP --add-noqa old.py
```

```text
Added 11 noqa directives.
```

```python
import sys  # noqa: F401, I001
import os  # noqa: F401
from collections import *  # noqa: F403
import json, re  # noqa: E401, F401


def total(prices, tax = 0.2, seen=[]):  # noqa: B006
    result = 0  # noqa: W291
    unused = 5  # noqa: F841
    for p in prices:
        if p == None:  # noqa: E711
            continue
        result = result + p * (1 + tax)
    print("The grand total for this basket of products, including all taxes and fees, is: " + str(result))  # noqa: E501
    return result


class Basket(object):  # noqa: UP004
    def __init__(self, items):
        self.items = items

    def names(self):
        return ["%s" % i for i in self.items]  # noqa: UP031
```

Eleven comments, one per finding. The project is now **clean** according to the new configuration:

```bash
uv run ruff check --select E,F,W,I,B,UP old.py
```

```text
All checks passed!
```

5. **Switch on the check for new code**: from now on, no new violation gets in (section 8 and core.29 run this check automatically).
6. **Pay the debt over time.** Each time someone touches a file, they remove its `noqa` comments and fix the findings. `--select RUF100` tells you when a comment is no longer needed.

The result: one clean starting point, no giant fix commit, and no way to make things worse. Without the baseline, a project that is not clean can never turn the check on, because it would fail on day one.

### 7.2 Keep the history readable

Two git features help after a big formatting commit. Git can **ignore chosen commits in `git blame`** (a file `.git-blame-ignore-revs` that lists the formatting commit, and the setting `blame.ignoreRevsFile`), so that blame still points at the commit that wrote the line, not the one that only re-wrapped it. See the git documentation of `git blame --ignore-revs-file`.

> **Predict the output.** After the baseline, a teammate adds a new function with an unused import. Does `ruff check` pass?

<details><summary>Answer</summary>

**No.** The `noqa` comments exist only on the lines that existed when you ran `--add-noqa`. The new line has no comment, so its `F401` is reported and the check fails. That is the whole point: old debt is silenced, new debt is blocked.

</details>

## 8. pre-commit: hooks that block a bad commit

### 8.1 The idea

Git can run a program **before** it makes a commit: a **hook**, a script in `.git/hooks/pre-commit`. If the script exits with an error, git **refuses** the commit. That is a good place for Ruff: bad code never enters the history.

Writing the hook script by hand is awkward, and `.git/` is **not** shared through git, so every clone would have to set it up again. **pre-commit** is a small tool that solves both: you describe the hooks in a file `.pre-commit-config.yaml` (which **is** committed and shared), and `pre-commit install` writes the git hook for you. pre-commit also downloads each tool from its repository and caches an isolated environment for it, so everyone runs the same version.

### 8.2 The configuration file

A scratch repository with the file below. The `rev` pins the exact version of each hook repository, like a lock file:

```yaml
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v6.0.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.17.6
    hooks:
      - id: ruff-check
      - id: ruff-format
```

| Key | Meaning |
|---|---|
| `repo` | where the hooks live (a git repository URL) |
| `rev` | the tag or commit to use: **pin it**, so that everyone runs the same version |
| `hooks` / `id` | which hooks of that repository to run |
| `args` (optional) | extra command-line arguments for a hook, for example `[--fix]` |
| `files` / `exclude` (optional) | regular expressions: run only on matching paths / skip matching paths |
| `types` (optional) | run only on certain kinds of file, for example `[python]` |

The first repository gives three small housekeeping hooks (trailing whitespace, the final newline, YAML syntax). The second gives Ruff: `ruff-check` is the linter, `ruff-format` is the formatter. (Hook ids can be renamed between releases of a hook repository; read its README for the version you pin.)

A hook runs **only on the files in the commit** (the staged files), unless you ask for all files. A hook whose `files`, `exclude` or `types` match none of them is **skipped**.

### 8.3 Install it

```bash
uvx pre-commit install
```

```text
pre-commit installed at .git/hooks/pre-commit
```

(`uvx pre-commit` runs the tool without installing it for good; `uv tool install pre-commit` would install it on your `PATH`.) The hook file now exists in `.git/hooks`, written by pre-commit; its first lines say so:

```text
#!/usr/bin/env bash
[File generated by pre-commit: https://pre-commit.com]
[ID: 138fd403232d2ddd5efb44317e38bf03]
```

(The `ID` line is machine-specific.) Nobody has to remember anything now: every `git commit` in this clone runs the hooks.

### 8.4 A commit that fails

The file we try to commit, `greet.py`, has an unused import, a missing blank line before the function, and `== None`:

```python
import os
def greet(name):
    if name == None:
        return "hello"
    return "hello " + name
```

```bash
git add -A
git commit -m "add greet"
```

```text
[INFO] Initializing environment for https://github.com/pre-commit/pre-commit-hooks.
[INFO] Initializing environment for https://github.com/astral-sh/ruff-pre-commit.
[INFO] Installing environment for https://github.com/pre-commit/pre-commit-hooks.
[INFO] Once installed this environment will be reused.
[INFO] This may take a few minutes...
[INFO] Installing environment for https://github.com/astral-sh/ruff-pre-commit.
[INFO] Once installed this environment will be reused.
[INFO] This may take a few minutes...
trim trailing whitespace.................................................Passed
fix end of files.........................................................Passed
check yaml...............................................................Passed
ruff check...............................................................Failed
- hook id: ruff-check
- exit code: 1

I001 [*] Import block is un-sorted or un-formatted
 --> greet.py:1:1
  |
1 | import os
  | ^^^^^^^^^
2 | def greet(name):
3 |     if name == None:
  |
help: Organize imports
  |
1 | import os
2 +
3 +
4 | def greet(name):
  |

F401 [*] `os` imported but unused
 --> greet.py:1:8
  |
1 | import os
  |        ^^
2 | def greet(name):
3 |     if name == None:
  |
help: Remove unused import: `os`
  |
  - import os
1 | def greet(name):
  |

E711 Comparison to `None` should be `cond is None`
 --> greet.py:3:16
  |
1 | import os
2 | def greet(name):
3 |     if name == None:
  |                ^^^^
4 |         return "hello"
5 |     return "hello " + name
  |
help: Replace with `cond is None`
  |
2 | def greet(name):
  -     if name == None:
3 +     if name is None:
4 |         return "hello"
  |
note: This is an unsafe fix and may change runtime behavior

Found 3 errors.
[*] 2 fixable with `--fix` (1 unsafe fix available with `--fix --unsafe-fixes`).

ruff format..............................................................Failed
- hook id: ruff-format
- files were modified by this hook

1 file reformatted
```

(Machine-specific: the `[INFO]` lines about setting up environments appear only the first time, because pre-commit downloads and caches each hook; the first run needs a network.) Read the report from top to bottom:

- Each hook prints one line: its name, then `Passed`, `Failed` or `Skipped`. The three housekeeping hooks passed.
- **`ruff check` failed**: it printed the same messages you know from section 3, with exit code 1. The commit is **refused**: git created no commit.
- **`ruff format` also failed**, with "files were modified by this hook": the formatter does not complain, it **rewrites** the file and then reports failure, so that you notice the change.

And now the trap of this section. Look at the state of the working folder:

```bash
git status --short
```

```text
A  .gitignore
A  .pre-commit-config.yaml
AM greet.py
A  pyproject.toml
```

`AM greet.py` means: **A**dded to the index (the version you staged) and **M**odified in the working folder (the version the formatter wrote). The hook changed the file **after** you staged it. If you simply repeat `git commit`, you will commit the **old** staged version again and fail again. After a hook modifies files, you must **`git add` them again** (and read what changed).

We fix the file by hand, in the way the messages said (remove the import, `is None`), stage it, and commit:

```python
def greet(name):
    if name is None:
        return "hello"
    return "hello " + name
```

```bash
git add -A
git commit -m "add greet"
```

```text
trim trailing whitespace.................................................Passed
fix end of files.........................................................Passed
check yaml...............................................................Passed
ruff check...............................................................Passed
ruff format..............................................................Passed
[master (root-commit) 02e1df5] add greet
 4 files changed, 25 insertions(+)
 create mode 100644 .gitignore
 create mode 100644 .pre-commit-config.yaml
 create mode 100644 greet.py
 create mode 100644 pyproject.toml
```

(Machine-specific: the commit hash.) All five hooks pass, and only now git creates the commit.

### 8.5 Hooks that fix, and hooks that only check

Some hooks **repair** the file and report failure (the whitespace hook, the formatter, and `ruff-check` if you give it `args: [--fix]`). Look at a file with trailing whitespace:

```bash
git add shout.py
git commit -m "add shout"
```

```text
trim trailing whitespace.................................................Failed
- hook id: trailing-whitespace
- exit code: 1
- files were modified by this hook

Fixing shout.py

fix end of files.........................................................Passed
check yaml...........................................(no files to check)Skipped
ruff check...............................................................Passed
ruff format..............................................................Passed
```

```bash
git status --short
```

```text
AM shout.py
```

The hook fixed `shout.py` (`Fixing shout.py`) and failed on purpose, so that you review the change. The `YAML` hook says `(no files to check) Skipped`: no YAML file was part of this commit. Stage the repaired file and commit again:

```bash
git add shout.py
git commit -m "add shout"
```

```text
trim trailing whitespace.................................................Passed
fix end of files.........................................................Passed
check yaml...........................................(no files to check)Skipped
ruff check...............................................................Passed
ruff format..............................................................Passed
[master 44722ff] add shout
 1 file changed, 2 insertions(+)
 create mode 100644 shout.py
```

A hook that **fixes** is convenient. A hook that only **checks** is stricter and never touches your files. Use the second kind if you do not want a hook to edit your work behind your back.

### 8.6 Running the hooks by hand, and skipping them

To check **every** file in the repository, not just the staged ones (after a config change, or the first time you adopt the hooks):

```bash
uvx pre-commit run --all-files
```

```text
[INFO] Installing environment for https://github.com/pre-commit/pre-commit-hooks.
[INFO] Once installed this environment will be reused.
[INFO] This may take a few minutes...
[INFO] Installing environment for https://github.com/astral-sh/ruff-pre-commit.
[INFO] Once installed this environment will be reused.
[INFO] This may take a few minutes...
trim trailing whitespace.................................................Passed
fix end of files.........................................................Passed
check yaml...............................................................Passed
ruff check...............................................................Passed
ruff format..............................................................Passed
```

Sometimes you must commit even though a hook complains (an emergency, or a hook that is broken). Two escape hatches exist:

```bash
SKIP=ruff-check,ruff-format git commit -m "skip the hooks"
git commit --no-verify -m "no hooks at all"
```

```text
check yaml...........................................(no files to check)Skipped
ruff check..............................................................Skipped
ruff format.............................................................Skipped
[master 9f93a20] skip the hooks
 1 file changed, 1 insertion(+)
 create mode 100644 bad.py
```

`SKIP` names the hooks to skip, and they are printed as `Skipped`. `--no-verify` skips the whole mechanism. Both work, and both are **honour-system**: nothing stops a colleague from using them. That is why the same checks must also run in **CI** on the server (core.29), where they cannot be bypassed from a laptop.

### 8.7 Keeping hooks up to date

The `rev` is pinned, so a hook does not change until you change it. The command `uvx pre-commit autoupdate` rewrites each `rev` to the newest tag (not run here, because it would change the file; review the diff before you commit it). The hook environments are cached on disk (in the `~/.cache/pre-commit` folder), so after the first run, a commit pays only for the checks themselves.

> **Predict the output.** A commit contains only `README.md` and a YAML file. Which of the five hooks in our configuration run, and which are skipped?

<details><summary>Answer</summary>

The three housekeeping hooks (`trailing-whitespace`, `end-of-file-fixer`, `check-yaml`) run: they apply to text files, and the YAML hook has a YAML file. `ruff-check` and `ruff-format` are **skipped** ("no files to check"): the commit has no Python files, and these hooks are limited to Python. (Skipped hooks show as `Skipped`, as we saw for the YAML hook in section 8.5.)

</details>

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw a gate on the path between 'git add' and 'the commit history'. The gate has five checkpoints in a row labelled trailing-whitespace, end-of-file-fixer, check-yaml, ruff-check, ruff-format. A file named greet.py walks through: three green ticks, then a red cross at ruff-check with the message list, then a second red cross at ruff-format with a small 'file rewritten' wand, and the gate stays closed ('commit refused'). Next scene: the file comes back fixed with a 'git add again' arrow, passes five green ticks and the gate opens to the history. A side door labelled '--no-verify' is open but has a sign 'honour system: CI checks again'."

## 9. Common traps

### 9.1 Trusting the default rule list

The default set depends on the Ruff version, and in the version of this chapter it did not include `E501`, `W291` or `E711`. Write your own `select`.

### 9.2 Running the formatter before the fixes

Format last (section 5.4). A hook order of "format, then lint with `--fix`" can leave the file unformatted at commit time.

### 9.3 Applying unsafe fixes without reading them

`--unsafe-fixes` changed the default argument of a function in section 5.2. Always run with `--diff` first.

### 9.4 A blanket `# noqa`

It hides rules you have not even turned on yet. Use `# noqa: CODE`, and check for dead ones with `RUF100`.

### 9.5 A typo in a noqa code

`# noqa: e501` (lower case) did not silence anything, and gave only a warning. After writing a `noqa`, run the check and see the line go quiet.

### 9.6 Forgetting to re-stage after a hook edited a file

You staged `greet.py`, the formatter rewrote it, and the next `git commit` committed the old version or failed again (section 8.4). After a failed commit, read `git status`, and `git add` the repaired files.

### 9.7 Skipping the hooks and never telling CI

`--no-verify` is allowed, but the same checks must run on the server. Otherwise "it is checked on commit" is only true for people who do not skip.

### 9.8 One giant commit

Turning on a new rule set and fixing 600 findings in one commit hides real changes and creates conflicts. Use the staged adoption of section 7: format first (alone), then imports, then baseline.

### 9.9 Unpinned hooks

A `rev: main` (a moving branch) means two people run different versions. Pin a tag, and update it on purpose with `pre-commit autoupdate`.

### 9.10 A noisy rule set

If every file has 30 findings, nobody reads them. Start small (`E`, `F`, `I`), then add families when the count is zero.

## 10. Project: a tiny linter

**Goal.** See how a linter works inside by writing a small one. It checks three rules, honours `# noqa` and the `select` and `ignore` settings, and produces **exactly the same findings as Ruff** on a sample file. You will compare it with the real tool.

### 10.1 The sample file

```python run
SAMPLE = "\n".join([
    "import os, sys",
    "import json",
    "import re  # noqa: F401",
    "from math import pi, e",
    "",
    "",
    "def area(r):   ",
    "    if r == None:",
    "        return 0",
    "    return pi * r * r",
    "",
    "",
    "def describe(name):",
    '    print("This message is intentionally long so that it passes the limit of eighty-eight chars.")',
    '    print("This second message is also very long, but it is allowed to be: a log test needs it.")  # noqa: E501',
    "    return json.dumps(name)  # noqa",
]) + "\n"

for number, line in enumerate(SAMPLE.splitlines(), start=1):
    print(f"{number:2d} {len(line):3d} {line[:60]!r}")
```
```text
 1  14 'import os, sys'
 2  11 'import json'
 3  23 'import re  # noqa: F401'
 4  22 'from math import pi, e'
 5   0 ''
 6   0 ''
 7  15 'def area(r):   '
 8  17 '    if r == None:'
 9  16 '        return 0'
10  21 '    return pi * r * r'
11   0 ''
12   0 ''
13  19 'def describe(name):'
14  98 '    print("This message is intentionally long so that it pas'
15 111 '    print("This second message is also very long, but it is '
16  35 '    return json.dumps(name)  # noqa'
```

(Line 7 deliberately ends with three spaces. The second column is the line length: lines 14 and 15 are over 88.) What does the **real** Ruff say about this file, for the three rules we implement here?

```bash
uv run ruff check --isolated --select E501,W291,E711 --output-format concise sample.py
```

```text
sample.py:7:13: W291 [*] Trailing whitespace
sample.py:8:13: E711 Comparison to `None` should be `cond is None`
sample.py:14:89: E501 Line too long (98 > 88)
Found 3 errors.
[*] 1 fixable with `--fix` (1 unsafe fix available with `--fix --unsafe-fixes`).
```

And with `# noqa` comments **ignored** (`--ignore-noqa`), so that you see what they were hiding:

```bash
uv run ruff check --isolated --select E501,W291,E711 --output-format concise --ignore-noqa sample.py
```

```text
sample.py:7:13: W291 [*] Trailing whitespace
sample.py:8:13: E711 Comparison to `None` should be `cond is None`
sample.py:14:89: E501 Line too long (98 > 88)
sample.py:15:89: E501 Line too long (97 > 88)
Found 4 errors.
[*] 1 fixable with `--fix` (1 unsafe fix available with `--fix --unsafe-fixes`).
```

Line 15's `E501` is hidden by its `# noqa: E501`. Our linter must reproduce **both** lists.

### 10.2 Three small tools

First, reading a `noqa` comment. The comment must be found **outside** quoted strings (a `#` inside a string is not a comment), and it must **start** with `noqa`. The function returns `None` (no directive), `"all"` (blanket) or the set of codes:

```python run
import re

NOQA = re.compile(r"^#\s*noqa(?:\s*:\s*(?P<codes>.*))?$", re.IGNORECASE)
CODE = re.compile(r"[A-Z]+[0-9]+$")


def comment_start(line):
    """Index of the first '#' that is not inside a quoted string, or -1."""
    quote = None
    i = 0
    while i < len(line):
        ch = line[i]
        if quote:
            if ch == "\\":
                i += 1
            elif ch == quote:
                quote = None
        elif ch in "'\"":
            quote = ch
        elif ch == "#":
            return i
        i += 1
    return -1


def parse_noqa(line):
    """None (no directive), "all" (blanket) or a set of codes."""
    start = comment_start(line)
    if start < 0:
        return None
    match = NOQA.match(line[start:])
    if not match:
        return None
    if match.group("codes") is None:
        return "all"
    codes = set()
    for word in re.split(r"[,\s]+", match.group("codes").strip()):
        if not CODE.match(word):
            break
        codes.add(word)
    return codes or None


for text in [
    "x = 1",
    "x = 1  # noqa",
    "x = 1  #noqa: E501",
    "x = 1  # NOQA: E501, F401",
    "x = 1  # noqa: F401 E501 because the text is a log line",
    "x = '# noqa'",
    "x = 1  # explain; noqa: E501",
    "x = 1  # noqa: e501",
]:
    print(f"{text!r:62s} -> {parse_noqa(text)}")
```
```text
'x = 1'                                                        -> None
'x = 1  # noqa'                                                -> all
'x = 1  #noqa: E501'                                           -> {'E501'}
'x = 1  # NOQA: E501, F401'                                    -> {'F401', 'E501'}
'x = 1  # noqa: F401 E501 because the text is a log line'      -> {'F401', 'E501'}
"x = '# noqa'"                                                 -> None
'x = 1  # explain; noqa: E501'                                 -> None
'x = 1  # noqa: e501'                                          -> None
```

Check the table of section 6.2 against these results: the same eight spellings give the same verdicts as the real tool (a lower-case code, a `noqa` that is not first, and a `noqa` inside a string all give `None`). The loop in `parse_noqa` stops at the first word that is not a code, which is why the words "because the text is a log line" are ignored.

Second, the select and ignore rule of section 4.3:

```python run
def is_selected(code, select, ignore):
    """The longest matching prefix wins; on a tie, ignore wins."""
    best_select = max((len(p) for p in select if code.startswith(p)), default=-1)
    best_ignore = max((len(p) for p in ignore if code.startswith(p)), default=-1)
    return best_select > best_ignore


for select, ignore in [(["E"], ["E501"]), (["E501"], ["E"]), (["E5"], ["E501"]), (["E50"], ["E5"])]:
    print(f"select {select!s:10s} ignore {ignore!s:9s} E501 on: {is_selected('E501', select, ignore)}   E711 on: {is_selected('E711', select, ignore)}")
```
```text
select ['E']      ignore ['E501']  E501 on: False   E711 on: True
select ['E501']   ignore ['E']     E501 on: True   E711 on: False
select ['E5']     ignore ['E501']  E501 on: False   E711 on: False
select ['E50']    ignore ['E5']    E501 on: True   E711 on: False
```

These four rows match the table of section 4.3 exactly (`E501` and `E711` are two of the four rules we tested there). `default=-1` is what makes "no prefix matches" lose against any match, including a match of length 1.

### 10.3 The rules and the linter

Each rule returns `(line, column, code)`, with line and column counted from 1 like Ruff does. `E501` reports the column where the limit is crossed; `W291` the column where the trailing spaces start; `E711` the column of the `None`.

```python run
def find_violations(lines, line_length):
    found = []
    for number, line in enumerate(lines, start=1):
        if len(line) > line_length:                                   # E501
            found.append((number, line_length + 1, "E501"))
        stripped = line.rstrip()
        if stripped and stripped != line:                             # W291
            found.append((number, len(stripped) + 1, "W291"))
        match = re.search(r"(==|!=)\s*None\b", line)                  # E711
        if match:
            found.append((number, line.index("None", match.start()) + 1, "E711"))
    return found


def lint(source, select, ignore=(), line_length=88, use_noqa=True):
    lines = source.splitlines()
    result = []
    for number, column, code in find_violations(lines, line_length):
        if not is_selected(code, select, ignore):
            continue
        noqa = parse_noqa(lines[number - 1]) if use_noqa else None
        if noqa == "all" or (noqa and code in noqa):
            continue
        result.append((number, column, code))
    return sorted(result)


rules = ["E501", "W291", "E711"]
print("with noqa   :", lint(SAMPLE, rules))
print("ignore noqa :", lint(SAMPLE, rules, use_noqa=False))
print("select E, ignore E501:", lint(SAMPLE, ["E"], ["E501"]))
```
```text
with noqa   : [(7, 13, 'W291'), (8, 13, 'E711'), (14, 89, 'E501')]
ignore noqa : [(7, 13, 'W291'), (8, 13, 'E711'), (14, 89, 'E501'), (15, 89, 'E501')]
select E, ignore E501: [(8, 13, 'E711')]
```

Compare with Ruff. The first line has the three findings of the real run, at the same lines and columns: `W291` at 7:13, `E711` at 8:13, `E501` at 14:89. The second has the fourth finding, 15:89, that the `noqa` was hiding, exactly as the `--ignore-noqa` run showed. The third line shows `select`/`ignore` working: with `E501` ignored, only `E711` is left (`W291` is not an `E` rule).

A teaching linter is much simpler than the real one in many ways. It treats every line alike (no `E501` exceptions for URLs and pragma comments), it searches `== None` with a regular expression (so a `== None` inside a string would be a false alarm), and it knows three rules. Ruff parses the whole program into a syntax tree, which is why it can tell a name from a string. But the **shape** is the same: for every rule, find the places; then keep the ones that are selected; then drop the ones with a matching `noqa`; then sort.

### 10.4 Your turn: F401

The fourth rule, `F401` (an import that is never used), is the extension. A first version by regular expression, for imports of the forms `import a`, `import a, b`, `from m import a, b`: collect the imported names with their columns, then report each name that appears **nowhere else** in the code (outside comments and outside the import lines themselves). The real Ruff output on the same sample, for all four rules:

```bash
uv run ruff check --isolated --select E501,W291,E711,F401 --output-format concise sample.py
```

```text
sample.py:1:8: F401 [*] `os` imported but unused
sample.py:1:12: F401 [*] `sys` imported but unused
sample.py:4:22: F401 [*] `math.e` imported but unused
sample.py:7:13: W291 [*] Trailing whitespace
sample.py:8:13: E711 Comparison to `None` should be `cond is None`
sample.py:14:89: E501 Line too long (98 > 88)
Found 6 errors.
[*] 4 fixable with `--fix` (1 unsafe fix available with `--fix --unsafe-fixes`).
```

and with `--ignore-noqa`:

```text
sample.py:1:8: F401 [*] `os` imported but unused
sample.py:1:12: F401 [*] `sys` imported but unused
sample.py:3:8: F401 [*] `re` imported but unused
sample.py:4:22: F401 [*] `math.e` imported but unused
sample.py:7:13: W291 [*] Trailing whitespace
sample.py:8:13: E711 Comparison to `None` should be `cond is None`
sample.py:14:89: E501 Line too long (98 > 88)
sample.py:15:89: E501 Line too long (97 > 88)
Found 8 errors.
[*] 5 fixable with `--fix` (1 unsafe fix available with `--fix --unsafe-fixes`).
```

Note that the column of an `F401` is the column of the **name** (`os` at 8, `sys` at 12, `e` at 22), and that line 3 (`import re  # noqa: F401`) appears only when `noqa` is ignored. The last problem of this module (p012) asks for the complete linter, with all four rules.

> **Try it.** Add `F401` to `find_violations`, run `lint(SAMPLE, ["E501", "W291", "E711", "F401"])`, and compare with the real list above. Which two things make the column of `e` come out right?

<details><summary>Answer</summary>

(1) The position of each name must be found **inside the import line**: for `from math import pi, e`, start at the text after `import `, split by commas, and add the offset of each name (a column counted from 1). For `e` this gives 22. (2) "Used" must be tested **outside the import lines and outside comments**: otherwise `e` appears in `from math import pi, e` itself, and `os` appears in its own import line, so nothing would ever be unused. The result must be `[(1, 8, 'F401'), (1, 12, 'F401'), (4, 22, 'F401'), (7, 13, 'W291'), (8, 13, 'E711'), (14, 89, 'E501')]`.

</details>

## Summary

- A **linter** (`ruff check`) finds suspicious code; a **formatter** (`ruff format`) lays code out and never changes its meaning. Ruff does the work of Flake8, isort, Black and pyupgrade in one fast program.
- In a uv project: `uv add --dev ruff`, then `uv run ruff check` and `uv run ruff format`. One-off: `uvx ruff`.
- A violation shows a **rule code** (`E711`), the place (`file:line:column`), the marked code and a help text. `ruff rule CODE` explains any rule, including its **fix safety**. Prefixes name families: `E`/`W` pycodestyle, `F` Pyflakes, `I` isort, `B` bugbear, `UP` pyupgrade.
- **Do not rely on the default rule set**: it depends on the version (in this chapter, 407 rules, without `E501`, `W291` and `E711`). Write `select` yourself.
- Configure under `[tool.ruff]` (`line-length`) and `[tool.ruff.lint]` (`select`, `ignore`, `per-file-ignores`). When select and ignore overlap, **the longest prefix wins and a tie goes to ignore**.
- `--fix` applies **safe** fixes (the program means the same). **Unsafe** fixes (`--unsafe-fixes`) might change behaviour: read `--diff` first. Some findings have no fix at all.
- Run **lint fixes first, formatter last**, so that the formatter has the last word on layout.
- `# noqa: CODE` silences one line. Prefer the specific form with a reason, never a blanket one. A typo in the code (lower case) silences nothing. `RUF100` finds useless `noqa` comments. Choose the **smallest scope**: line, file, per-file ignore, project ignore.
- Adopt Ruff in an old project in **steps**: format alone, then imports, then count with `--statistics`, then baseline with `--add-noqa`, then tighten over time.
- **pre-commit** reads `.pre-commit-config.yaml` (pinned `rev`s) and installs a git hook with `pre-commit install`. A failing hook **refuses the commit**. Hooks run on staged files, can fix files (then you must `git add` again), and show `Skipped` when no file matches. `SKIP=` and `--no-verify` bypass them, so CI must repeat the checks.
- A linter is, inside, a list of rules that find `(line, column, code)`, filtered by `select`/`ignore` and by `noqa`, then sorted.

## Checklist

Tick each one only when you can do it **without looking**.

- [ ] I can say what a linter changes and what a formatter changes, in one sentence each.
- [ ] I can add Ruff to a uv project and run `ruff check` and `ruff format` through `uv run`.
- [ ] I can read `E711 ... app.py:11:17` and say the rule, the file, the line and the column, and where to look the rule up.
- [ ] I can name the families `E`, `W`, `F`, `I`, `B`, `UP`.
- [ ] I can write `[tool.ruff]` and `[tool.ruff.lint]` with `line-length`, `select`, `ignore` and one `per-file-ignores` entry.
- [ ] I can say which rule wins in `select = ["E501"]`, `ignore = ["E"]`, and why.
- [ ] I can explain a safe fix and an unsafe fix, with one example of each.
- [ ] I can explain why the formatter runs after the lint fixes.
- [ ] I can write `# noqa: E501` correctly, name a spelling that does **not** work, and find useless ones with `RUF100`.
- [ ] I can describe the staged way to adopt Ruff in an old project.
- [ ] I can write a `.pre-commit-config.yaml` with Ruff, install it, and explain why a failed commit needs a new `git add`.
- [ ] I can say when a hook is skipped, and why CI must repeat the checks.

## Further reading

- The Ruff documentation (docs.astral.sh/ruff): the pages "Configuring Ruff", "Rules", "Linter" (fix safety) and "Formatter". Rule names, defaults and output change between versions, so read the page for your version.
- `ruff rule CODE`, `ruff check --help` and `ruff format --help`: always match the version you have installed.
- The pre-commit documentation (pre-commit.com): "Adding pre-commit plugins to your project", and the list of supported hooks.
- The README of the `ruff-pre-commit` repository: the current hook ids and a configuration to copy.
- core.20 in this course (code quality: the names and the habits), core.25 (uv: `uv add --dev`, `uvx`), core.29 (running the same checks in CI), and core.30 for why Ruff and uv are written in Rust.
