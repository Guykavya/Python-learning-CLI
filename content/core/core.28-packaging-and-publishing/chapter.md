# Chapter 28: Packaging and publishing

In chapter 13 you learned what a package is, what `pyproject.toml` contains, and what a wheel and an sdist are. In chapter 25 you used uv to run a project. This chapter takes the next step: **sending your code to other people** as a proper, versioned release that anyone can `pip install` or `uv add`.

A release is more than a zip file. It has a **version number** that other tools can sort and compare, **metadata** that an index such as PyPI shows and checks, **entry points** that create commands, and an **archive format** with strict rules. If you know the rules, publishing is a short and boring checklist, which is exactly what you want. If you do not, you will meet them one at a time, as errors, after you have already uploaded something that **can never be changed**.

By the end of this chapter you reach three outcomes:

- You can **build a wheel and an sdist and say what is inside each**.
- You can **choose the next version number for a change**.
- You can **publish to TestPyPI with your own account and install from it** (this one is a lab you do yourself; section 7 says why).

Along the way you will answer these questions:

- What is a version, exactly? Why is `1.0` equal to `1.0.0`, and why is `1.0rc1` older than `1.0`?
- What do major, minor and patch promise to the people who depend on you?
- Which fields does PyPI require, and which does it merely like?
- How does one line in `pyproject.toml` create the command `greet` in a user's terminal?
- What is inside a wheel, byte by byte, and what is the `RECORD` file for?
- Which of your files are shipped, and how do you keep a scratch file or a secret out?
- What does `twine check` catch, and what is a clean install test?
- Why can a version be uploaded only once, and what is "trusted publishing"?

Prerequisites: core.13 sections 15 to 17 (`pyproject.toml`, wheel and sdist, the src layout) and core.25 (uv). This chapter does **not** repeat them. It adds versions, metadata, entry points, a close look inside the archives, checks, and the publishing rules.

## How to use this chapter

- Work in a **scratch folder**. The commands here create files and folders, but nothing here uploads anything.
- **Every command output below was captured by really running it** with **uv 0.13.12** (its `uv_build` backend), **twine** and **packaging** from `uvx`, on Linux, with Python 3.11 for the install test. The lab project is called `greetkit` and uses the made-up identity `Practice User <practice@example.com>`.
- **Machine-specific values** are labelled: paths (shown as `/home/you/pkglab/...`), version numbers of tools, sizes and timings. The sizes of the archives and the hashes depend on the exact file contents.
- **We never publish.** The chapter builds, inspects and checks locally. The upload step is described, with no invented output, and is a lab problem that **you** do with **your own** account and token.
- Tool output changes between versions. The ideas (versions, metadata, wheel layout, immutability) are stable.
- The tests of this module's problems model these rules in pure Python (`tomllib`, `zipfile`, `hashlib`, `fnmatch`). They never build, upload or contact an index.
- Where a block says "Predict the output", decide first, then open the hidden answer.

## Table of contents

1. [What a release is](#1-what-a-release-is)
2. [Versions: PEP 440 and semantic versioning](#2-versions-pep-440-and-semantic-versioning)
3. [Metadata that PyPI needs](#3-metadata-that-pypi-needs)
4. [Entry points and console scripts](#4-entry-points-and-console-scripts)
5. [uv build: inside a wheel and an sdist](#5-uv-build-inside-a-wheel-and-an-sdist)
6. [Checking a build](#6-checking-a-build)
7. [TestPyPI, PyPI, tokens and immutable releases](#7-testpypi-pypi-tokens-and-immutable-releases)
8. [Changelog and release checklist](#8-changelog-and-release-checklist)
9. [Common traps](#9-common-traps)
10. [Project: build a wheel by hand](#10-project-build-a-wheel-by-hand)
11. [Summary](#summary)

## 1. What a release is

### 1.1 From a folder to something installable

Your source folder is for **you**. A **release** is the same code, frozen at a moment, with a name and a version, in a form that tools can install without understanding your project. A release has four parts:

| Part | What it is | Example |
|---|---|---|
| **Name** | what people type to install it | `greetkit` |
| **Version** | which snapshot | `0.1.0` |
| **Archives** | the files to download: a **wheel** (ready to unzip) and an **sdist** (source, to build) | `greetkit-0.1.0-py3-none-any.whl`, `greetkit-0.1.0.tar.gz` |
| **Metadata** | description, author, licence, Python versions, dependencies, commands | the file `METADATA` inside both |

The pipeline of the whole chapter is short:

```text
source folder --uv build--> dist/ (wheel + sdist) --twine check--> clean install test --upload--> index (PyPI)
```

Everything on the left of the upload happens **on your machine, and can be repeated** as many times as you like. The upload is the one step that **cannot be undone** (section 7). So the chapter spends its time on the left side.

### 1.2 The lab project

All examples use one small project. `uv init --lib` creates it (chapter 25 explained the command):

```bash
uv init --lib greetkit
```

```text
Initialized project `greetkit` at `/home/you/pkglab/greetkit`
```

```text
./.gitignore
./pyproject.toml
./.python-version
./README.md
./src/greetkit/__init__.py
./src/greetkit/py.typed
```

(The `.git` folder also exists; the list leaves it out.) The generated `pyproject.toml`, with the tool's placeholder description:

```toml
[project]
name = "greetkit"
version = "0.1.0"
description = "Add your description here"
readme = "README.md"
authors = [
    { name = "Practice User", email = "practice@example.com" }
]
requires-python = ">=3.11"
dependencies = []

[build-system]
requires = ["uv_build>=0.13.12,<0.14.0"]
build-backend = "uv_build"
```

(The `authors` line comes from the git identity on the machine; for this chapter we used a made-up identity. **Check this line before you publish anything**: it would otherwise put your real name and e-mail address on a public index, forever.) The build backend here is `uv_build`; any backend from chapter 13 works the same way for everything in this chapter.

We then gave the project a real module, a command-line function, a README and a licence, and filled in the metadata. The finished project is the subject of the next sections.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw a left-to-right pipeline with five boxes: 'source folder greetkit/ (pyproject.toml, src/greetkit, README.md, LICENSE)', 'uv build', 'dist/ with two files: greetkit-0.1.0-py3-none-any.whl and greetkit-0.1.0.tar.gz', 'twine check + clean install test', and 'PyPI'. Colour the first four boxes green with a loop arrow labelled 'repeat as often as you like', and the arrow into PyPI red with a padlock labelled 'this version number can never be uploaded again'."

## 2. Versions: PEP 440 and semantic versioning

### 2.1 What a version is

A version is not just text: tools must **sort** versions ("which is newer?") and **match** them (`>=1.2,<2`). Python's rules for this are written in **PEP 440**. A public version looks like this:

```text
[N!]N(.N)*[{a|b|rc}N][.postN][.devN][+local]
```

| Part | Example | Meaning |
|---|---|---|
| release | `1.4.2` | the numbers you bump: major, minor, micro (patch) |
| pre-release | `1.4.2a1`, `1.4.2b2`, `1.4.2rc1` | alpha, beta, release candidate: **before** the final release |
| post-release | `1.4.2.post1` | a small fix **after** the final release (packaging only, not code) |
| dev release | `1.4.2.dev3` | a snapshot **before** everything, even the alpha |
| local | `1.4.2+ubuntu1` | a label for a local build; PyPI **rejects** uploads with it |
| epoch | `2!1.0` | a last resort that outranks everything before it |

The packaging library implements these rules. Here is what the real thing says, for a list of strings in a random order:

```python
from packaging.version import Version

versions = ["1.0.post1", "1.0", "1.0rc1", "1.0b2", "1.0a1", "1.0.dev3",
            "1.0.0", "1.0.1", "1.10", "1.2", "2!0.1", "1.0+local"]
print([str(v) for v in sorted(Version(v) for v in versions)])
```

```text
['1.0.dev3', '1.0a1', '1.0b2', '1.0rc1', '1.0', '1.0.0', '1.0+local', '1.0.post1', '1.0.1', '1.2', '1.10', '2!0.1']
```

(`packaging` is not in the standard library, so this block was run with `uvx --with packaging python`, and is not a chapter-run block.) Read the order from the left: **dev < alpha < beta < release candidate < final < local < post-release**, then the next release. Three surprises are worth learning now:

- `1.0` and `1.0.0` are **the same version** (trailing zeros are ignored). That is why both appear next to each other above.
- `1.10` is **newer** than `1.2`. Numbers are compared as numbers, not as text. (As strings, `"1.10" < "1.2"`: a classic bug.)
- `1.0rc1` is **older** than `1.0`. A pre-release is a version **before** the release it is a candidate for.

The library also normalises spelling, and rejects text that is not a version:

```text
'1.0.0'        -> '1.0.0'        release=(1, 0, 0) pre=None post=None dev=None
'1.0rc1'       -> '1.0rc1'       release=(1, 0) pre=('rc', 1) post=None dev=None
'1.0-rc.1'     -> '1.0rc1'       release=(1, 0) pre=('rc', 1) post=None dev=None
'v1.2'         -> '1.2'          release=(1, 2) pre=None post=None dev=None
'1.0.post1'    -> '1.0.post1'    release=(1, 0) pre=None post=1 dev=None
'1.0.dev2'     -> '1.0.dev2'     release=(1, 0) pre=None post=None dev=2
'1.0+ubuntu1'  -> '1.0+ubuntu1'  release=(1, 0) pre=None post=None dev=None
'1.2.3.4.5'    -> '1.2.3.4.5'    release=(1, 2, 3, 4, 5) pre=None post=None dev=None
'banana'       -> InvalidVersion
'1.0..1'       -> InvalidVersion
'01.002'       -> '1.2'          release=(1, 2) pre=None post=None dev=None
```

`1.0-rc.1` becomes `1.0rc1`, a leading `v` is dropped, and `01.002` becomes `1.2`. `banana` and `1.0..1` are invalid. This is why `uv build` refuses a project whose version is `one.two`:

```text
Building source distribution...
error: Failed to build `/home/you/pkglab/greetkit`
  cause: Invalid metadata format in: pyproject.toml
  cause: TOML parse error at line 3, column 11
           |
         3 | version = "one.two"
           |           ^^^^^^^^^
         expected version to start with a number, but no leading ASCII digits were found
```

### 2.2 Writing a parser

Sorting needs a **key**: something Python can compare with `<`. The trick is to turn each part into a number or a tuple, so that "missing" becomes the right extreme. A final release has no pre-release part, and it must sort **after** `rc1`, so "no pre-release" becomes `+infinity` (in a tuple, a high rank). A dev-only release such as `1.0.dev3` must sort **before** even `1.0a1`, so its pre-release becomes `-infinity`. This is the whole idea behind PEP 440 ordering:

```python run
import re

PATTERN = re.compile(
    r"^v?(?P<release>\d+(?:\.\d+)*)"
    r"(?:[-_.]?(?P<pre>a|b|rc)[-_.]?(?P<pre_n>\d+))?"
    r"(?:\.post(?P<post>\d+))?"
    r"(?:\.dev(?P<dev>\d+))?$"
)
PRE_RANK = {"a": 0, "b": 1, "rc": 2}


def parse_version(text):
    match = PATTERN.match(text.strip().lower())
    if not match:
        raise ValueError(f"not a valid version: {text!r}")
    release = [int(part) for part in match["release"].split(".")]
    while len(release) > 1 and release[-1] == 0:      # 1.0.0 is 1.0
        release.pop()
    pre, post, dev = match["pre"], match["post"], match["dev"]
    if pre:
        pre_key = (PRE_RANK[pre], int(match["pre_n"]))
    elif dev and not post:
        pre_key = (-1, 0)                 # 1.0.dev3 sorts before 1.0a1
    else:
        pre_key = (3, 0)                  # a final release sorts after rc
    post_key = -1 if post is None else int(post)
    dev_key = float("inf") if dev is None else int(dev)
    return (tuple(release), pre_key, post_key, dev_key)


texts = ["1.0.post1", "1.0", "1.0rc1", "1.0b2", "1.0a1", "1.0.dev3",
         "1.0.0", "1.0.1", "1.10", "1.2"]
print(sorted(texts, key=parse_version))
print(parse_version("1.0") == parse_version("1.0.0"))
print(parse_version("1.10") > parse_version("1.2"), "1.10" > "1.2")
```
```text
['1.0.dev3', '1.0a1', '1.0b2', '1.0rc1', '1.0', '1.0.0', '1.0.post1', '1.0.1', '1.2', '1.10']
True
True False
```

Compare with the real list above (leave out `2!0.1` and `1.0+local`, which this simplified parser does not handle): the same order, with `1.0` and `1.0.0` neighbours. The only difference is that this version of the code has no epochs and no local labels, which are rare. Problem p001 asks you to write it.

### 2.3 Semantic versioning: what the numbers promise

PEP 440 says how versions **sort**. **Semantic versioning** (SemVer, `semver.org`) says what they **mean**. For a version `MAJOR.MINOR.PATCH`:

| Bump | When | Promise to the people who depend on you |
|---|---|---|
| **MAJOR** (`1.4.2` to `2.0.0`) | you changed or removed something that existing code may use (a **breaking** change) | "read the changelog; your code may need to change" |
| **MINOR** (`1.4.2` to `1.5.0`) | you **added** a feature in a compatible way | "everything that worked still works" |
| **PATCH** (`1.4.2` to `1.4.3`) | you fixed a bug, nothing else | "safe to upgrade" |

When you bump a level, **the lower levels reset to 0**: a minor bump from `1.4.2` gives `1.5.0`, not `1.5.2`. The biggest change in a release decides the bump: one breaking change plus ten fixes is a **major** release.

Two special cases. **Before 1.0** (`0.x.y`) the project says "the public interface is not stable": by a common convention, breaking changes bump the **minor** number (`0.4.0` to `0.5.0`). And a **pre-release** such as `1.5.0rc1` is not bumped: you move it to `rc2` or promote it to `1.5.0`.

`uv version` reads and writes the version in `pyproject.toml`, and can calculate the next one (here with `--dry-run`, so that nothing changes):

```bash
uv version
uv version --bump minor --dry-run
uv version --bump patch --dry-run
uv version --bump minor --bump beta --dry-run
```

```text
greetkit 0.1.0
```

```text
greetkit 0.1.0 => 0.2.0
```

```text
greetkit 0.1.0 => 0.1.1
```

```text
greetkit 0.1.0 => 0.2.0b1
```

Note the last one: `--bump minor --bump beta` gives `0.2.0b1`, a **beta of the next minor**. As a function (the same rule, without the pre-releases):

```python run
def bump(version, part):
    major, minor, patch = (int(n) for n in version.split("."))
    if part == "major":
        return f"{major + 1}.0.0"
    if part == "minor":
        return f"{major}.{minor + 1}.0"
    if part == "patch":
        return f"{major}.{minor}.{patch + 1}"
    raise ValueError(f"unknown part {part!r}")


def next_version(current, changes):
    """changes: a list of 'breaking', 'feature' or 'fix'. The biggest one wins."""
    if "breaking" in changes:
        return bump(current, "major")
    if "feature" in changes:
        return bump(current, "minor")
    if "fix" in changes:
        return bump(current, "patch")
    return current


print(bump("1.4.2", "minor"))
print(next_version("1.4.2", ["fix", "fix", "feature"]))
print(next_version("1.4.2", ["fix", "breaking", "feature"]))
print(next_version("1.4.2", []))
```
```text
1.5.0
1.5.0
2.0.0
1.4.2
```

Problems p002 and p006 are these two functions, with the 0.x rule and the errors for pre-releases.

### 2.4 Version constraints from the other side

You are also a **user** of versions: `requests>=2.31,<3` in your dependencies means "any 2.x from 2.31 on". SemVer is why that range makes sense: it trusts the library not to break compatibility inside a major version. It is a **promise, not a guarantee**: some projects do not follow SemVer, and any change can break someone who relied on a detail. That is the reason your lock file (chapter 25) records exact versions.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw a horizontal number line with these versions placed in order from left to right: 1.0.dev3, 1.0a1, 1.0b2, 1.0rc1, 1.0 (also labelled 1.0.0, same point), 1.0.post1, 1.0.1, 1.2, 1.10. Colour the pre-releases orange, the final release green with a star, the post-release blue. Underneath, draw a second row that shows the wrong string order, where '1.10' appears before '1.2', as a red warning."

> **Predict the output.** Your project is at `0.9.4`. Over the next weeks you remove a function that users import, add one new option, and fix two bugs. What does the "before 1.0" convention say the next version is? And what does strict SemVer (from 1.0 on) say, if the project were at `1.9.4`?

<details><summary>Answer</summary>

At `0.9.4`, by the convention a breaking change bumps the **minor** number: **`0.10.0`** (note that `0.10.0` is newer than `0.9.4`, because the numbers compare as numbers). At `1.9.4`, one breaking change decides: **`2.0.0`**. The feature and the fixes do not change the result: the biggest change wins.

</details>

## 3. Metadata that PyPI needs

### 3.1 The fields

The `[project]` table of `pyproject.toml` (chapter 13, section 15) is copied into a file called `METADATA` inside both archives, and PyPI shows it on your project page. Here is the complete file of the lab project:

```toml
[project]
name = "greetkit"
version = "0.1.0"
description = "Tiny greeting helpers, made to practise packaging."
readme = "README.md"
requires-python = ">=3.11"
license = "MIT"
license-files = ["LICENSE"]
authors = [{ name = "Practice User", email = "practice@example.com" }]
keywords = ["greeting", "example"]
classifiers = [
    "Programming Language :: Python :: 3",
    "Operating System :: OS Independent",
]
dependencies = []

[project.urls]
Homepage = "https://example.com/greetkit"
Source = "https://example.com/greetkit/source"

[project.scripts]
greet = "greetkit.cli:main"

[build-system]
requires = ["uv_build>=0.13.12,<0.14.0"]
build-backend = "uv_build"
```

| Field | Needed? | What it does |
|---|---|---|
| `name` | **yes** | the install name; see section 3.3 |
| `version` | **yes** (or `dynamic`) | section 2 |
| `description` | strongly advised | one line, shown in search results |
| `readme` | strongly advised | a file, shown as the project page; sets the content type from its extension |
| `requires-python` | strongly advised | stops installs on unsupported Pythons: `">=3.11"` |
| `license` | advised | an **SPDX expression** such as `"MIT"`; `license-files` names the file to ship |
| `authors` / `maintainers` | advised | names and e-mails (public!) |
| `dependencies` | if any | what pip must install together with yours |
| `keywords`, `classifiers` | optional | search words, and categories like `Programming Language :: Python :: 3` |
| `[project.urls]` | optional | the links on the project page: Homepage, Source, Issues |
| `[project.scripts]` | optional | commands to create: section 4 |

"Needed" means that without it the build or the upload fails. The advised ones are the ones a user wants to know before trusting a package. The backend checks the fields when it builds. Three failures, with the real messages:

```text
Building source distribution...
error: Failed to build `/home/you/pkglab/greetkit`
  cause: Invalid metadata format in: pyproject.toml
  cause: TOML parse error at line 3, column 11
           |
         3 | version = "one.two"
           |           ^^^^^^^^^
         expected version to start with a number, but no leading ASCII digits were found
```

```text
Building source distribution...
error: Failed to build `/home/you/pkglab/greetkit`
  cause: failed to open file `/home/you/pkglab/greetkit/MISSING.md`: No such file or directory (os error 2)
```

```text
Building source distribution...
error: Failed to build `/home/you/pkglab/greetkit`
  cause: Invalid project metadata
  cause: `project.license` is not a valid SPDX expression: MIT-ish
  cause: MIT-ish
         ^^^^^^^ unknown term
```

(The path is machine-specific.) The third one is worth noting: `license` must be a valid **SPDX** identifier (`MIT`, `Apache-2.0`, `BSD-3-Clause`, ...), not free text. These failures are good news: they happen on your machine, before an upload.

### 3.2 What ends up in METADATA

The built wheel contains a `METADATA` file. This is the real file for our project (the headers are shown in full; the text of the README follows them as the description, and is cut here):

```text
Metadata-Version: 2.4
Name: greetkit
Version: 0.1.0
Summary: Tiny greeting helpers, made to practise packaging.
Keywords: greeting,example
Author: Practice User
Author-email: Practice User <practice@example.com>
License-Expression: MIT
License-File: LICENSE
Classifier: Programming Language :: Python :: 3
Classifier: Operating System :: OS Independent
Requires-Python: >=3.11
Project-URL: Homepage, https://example.com/greetkit
Project-URL: Source, https://example.com/greetkit/source
Description-Content-Type: text/markdown

[the text of README.md follows here]
```

Each field of `pyproject.toml` became a header: `Name`, `Version`, `Summary` (the description), `Requires-Python`, `Project-URL` and so on. `Metadata-Version: 2.4` is the version of the metadata format itself, not of your package. `Description-Content-Type: text/markdown` was chosen from the `.md` extension of the readme; with a `.rst` file it would say `text/x-rst`.

Metadata is written as *email headers* (`Key: value` lines, a blank line, then a body). The standard library even has a parser for that format. Here is a tiny text of the same shape, read with `email.parser`:

```python run
from email.parser import Parser

text = """Metadata-Version: 2.4
Name: greetkit
Version: 0.1.0
Requires-Python: >=3.11
Classifier: Programming Language :: Python :: 3
Classifier: Operating System :: OS Independent

# greetkit

The description is the body.
"""
message = Parser().parsestr(text)
print(message["Name"], message["Version"])
print(message.get_all("Classifier"))
print(repr(message.get_payload().strip()))
```
```text
greetkit 0.1.0
['Programming Language :: Python :: 3', 'Operating System :: OS Independent']
'# greetkit\n\nThe description is the body.'
```

A field that may appear several times (`Classifier`, `Requires-Dist`) is read with `get_all`. This is how `pip` and `importlib.metadata` read your package's metadata.

### 3.3 Names: how `Foo_Bar` and `foo-bar` become one

Names have a rule too (PEP 503): **case does not matter, and any run of `-`, `_` and `.` means the same separator.** The normalised form is lower case with single hyphens. The real `packaging` result:

```text
'Foo_Bar'      -> 'foo-bar'
'foo.bar'      -> 'foo-bar'
'FOO--bar'     -> 'foo-bar'
'foo-_.bar'    -> 'foo-bar'
'Pillow'       -> 'pillow'
'ruamel.yaml'  -> 'ruamel-yaml'
```

So `Foo_Bar`, `foo.bar` and `FOO--bar` are all the project `foo-bar`. The index will refuse a **new** project whose normalised name already exists, which is also how typosquatting by punctuation is blocked. The rule is a one-line regular expression:

```python run
def normalize_name(name):
    return re.sub(r"[-_.]+", "-", name).lower()


for name in ["Foo_Bar", "foo.bar", "FOO--bar", "foo-_.bar", "Pillow", "ruamel.yaml"]:
    print(f"{name!r:14} -> {normalize_name(name)!r}")
```
```text
'Foo_Bar'      -> 'foo-bar'
'foo.bar'      -> 'foo-bar'
'FOO--bar'     -> 'foo-bar'
'foo-_.bar'    -> 'foo-bar'
'Pillow'       -> 'pillow'
'ruamel.yaml'  -> 'ruamel-yaml'
```

The **import** name is different: it is the folder name in `src/` (`greetkit`), must be a valid Python identifier, and has no relation to the project name except by convention (`Pillow` is imported as `PIL`). Also in **file names**, hyphens in the name become underscores (`foo_bar-1.0-py3-none-any.whl`), because a hyphen separates the fields of the file name.

### 3.4 Checking the metadata yourself

The metadata is a TOML file, and `tomllib` reads it. A function can check the things the build would, and a few it would not (a missing description is allowed by the build, but it is a poor release):

```python run
import tomllib

REQUIRED = ["name", "version", "description", "readme", "requires-python", "license"]


def check_metadata(text):
    project = tomllib.loads(text).get("project", {})
    problems = [f"missing {key}" for key in REQUIRED if key not in project]
    if "version" in project:
        try:
            parse_version(project["version"])
        except ValueError:
            problems.append(f"bad version {project['version']!r}")
    return sorted(problems)


good = """
[project]
name = "greetkit"
version = "0.1.0"
description = "Tiny greeting helpers."
readme = "README.md"
requires-python = ">=3.11"
license = "MIT"
"""
bad = """
[project]
name = "greetkit"
version = "one.two"
"""
print(check_metadata(good))
print(check_metadata(bad))
```
```text
[]
["bad version 'one.two'", 'missing description', 'missing license', 'missing readme', 'missing requires-python']
```

(The version check reuses `parse_version` from section 2.2.) Problem p005 is a longer version of this checker.

> **Predict the output.** Is `Greet_Kit` a valid name? What is its normalised form, and what is the name of the wheel for version `1.0` of a project with that name?

<details><summary>Answer</summary>

Yes, it is valid. Normalised: **`greet-kit`**. In the wheel file name, the hyphen becomes an underscore in the *name* field, so the wheel is `greet_kit-1.0-py3-none-any.whl` (build tools write the name with underscores because `-` separates the fields of the file name).

</details>

## 4. Entry points and console scripts

### 4.1 One line, one command

People expect to type `greet Asha`, not `python -m greetkit.cli Asha`. A **console script** is an **entry point**: a line in `pyproject.toml` that says "create a command named `greet` that calls the function `main` in the module `greetkit.cli`":

```toml
[project.scripts]
greet = "greetkit.cli:main"
```

The text on the right is `module:function` (a dotted module path, a colon, an attribute). The function called must be ready to be called with **no arguments** (it reads `sys.argv` itself). Our `cli.py`, which uses `argparse` from chapter 12:

```python
import argparse

from greetkit import __version__, hello


def main(argv=None):
    parser = argparse.ArgumentParser(prog="greet", description="Say hello.")
    parser.add_argument("name", nargs="?", default="world")
    parser.add_argument("--version", action="version", version=f"greetkit {__version__}")
    args = parser.parse_args(argv)
    print(hello(args.name))
```

The scripts are written to the wheel as a small text file, `entry_points.txt`, and the **installer** (not the builder) creates the actual command when it installs the wheel:

```text
[console_scripts]
greet = greetkit.cli:main
```

Because the installer creates the command, a wheel contains the **same** entry point on every operating system, and the installer makes a launcher that fits the system (a shell script on Linux and macOS, an `.exe` on Windows).

### 4.2 Install it and use it: the clean-environment test

The most important test of a package is to install it into a **new, empty** environment and run it from **outside** the project folder. That is what your users will do. With uv:

```bash
uv venv cleanenv
uv pip install --python cleanenv/bin/python greetkit/dist/greetkit-0.1.0-py3-none-any.whl
```

```text
Using Python 3.11.18 environment at: cleanenv
Resolved 1 package in 2ms
Prepared 1 package in 2ms
Installed 1 package in 1ms
 + greetkit==0.1.0 (from file:///home/you/pkglab/greetkit/dist/greetkit-0.1.0-py3-none-any.whl)
```

(Machine-specific: the timings, and the paths.) Now the command exists, and it works:

```bash
cleanenv/bin/greet Asha
cleanenv/bin/greet --version
```

```text
Hello, Asha!
```

```text
greetkit 0.1.0
```

The installer wrote the launcher that Python runs. It is a small text file in the environment's `bin/` folder:

```text
#!/bin/sh
'''exec' '/home/you/pkglab/cleanenv/bin/python' "$0" "$@"
' '''
# -*- coding: utf-8 -*-
import sys
from greetkit.cli import main
if __name__ == "__main__":
    if sys.argv[0].endswith("-script.pyw"):
        sys.argv[0] = sys.argv[0][:-11]
    elif sys.argv[0].endswith(".exe"):
        sys.argv[0] = sys.argv[0][:-4]
    sys.exit(main())
```

The launcher does exactly what the entry point said: `from greetkit.cli import main` and `sys.exit(main())`. The first lines make the script run with **this environment's** Python. And the package lives in `site-packages`, next to its `dist-info` folder. The last line of the output below is the content of the file `INSTALLER` inside it, which records which tool installed the package (`uv` here, `pip` for pip):

```bash
cd /tmp
cleanenv/bin/python -c "import greetkit; print(greetkit.__version__, greetkit.__file__)"
```

```text
0.1.0 /home/you/pkglab/cleanenv/lib/python3.11/site-packages/greetkit/__init__.py
```

```text
greetkit
greetkit-0.1.0.dist-info
uv
```

`__version__` comes from `importlib.metadata.version("greetkit")` in our `__init__.py`. That keeps the version in **one place** (`pyproject.toml`): the installed metadata is the single source of truth, and the code asks it. (The alternative, a `__version__ = "0.1.0"` string in the code, must be kept in sync by hand, and sooner or later it is not.)

### 4.3 Reading an entry point

Parsing `module:function` is small enough to write yourself, and it shows what the installer's launcher does with it:

```python run
import importlib


def parse_scripts(text):
    return dict(tomllib.loads(text).get("project", {}).get("scripts", {}))


def resolve(spec):
    """'pkg.mod:func' -> ('pkg.mod', 'func'). Rejects anything else."""
    module, colon, attr = spec.partition(":")
    parts = module.split(".")
    if not colon or not all(p.isidentifier() for p in parts) or not attr.isidentifier():
        raise ValueError(f"not a valid entry point: {spec!r}")
    return module, attr


scripts = parse_scripts('[project.scripts]\ngreet = "greetkit.cli:main"\nshout = "tools.cli:run"\n')
for command, spec in scripts.items():
    print(command, "->", resolve(spec))

for spec in ["greetkit.cli", "greetkit.cli:", ":main", "greetkit..cli:main", "greet kit:main"]:
    try:
        resolve(spec)
    except ValueError as error:
        print("ValueError:", error)

module, attr = resolve("json:dumps")                   # the same steps as the launcher
print(getattr(importlib.import_module(module), attr)({"ok": True}))
```
```text
greet -> ('greetkit.cli', 'main')
shout -> ('tools.cli', 'run')
ValueError: not a valid entry point: 'greetkit.cli'
ValueError: not a valid entry point: 'greetkit.cli:'
ValueError: not a valid entry point: ':main'
ValueError: not a valid entry point: 'greetkit..cli:main'
ValueError: not a valid entry point: 'greet kit:main'
{"ok": true}
```

The last three lines do what the launcher does: import the module, take the attribute, call it. Problem p007 asks for `parse_scripts` and `resolve`.

### 4.4 Other entry point groups

`[project.scripts]` is one **group** of entry points. There are others: `[project.gui-scripts]` (for windowed programs) and `[project.entry-points."group.name"]`, which is how **plugins** work: pytest finds plugins in the group `pytest11`, and a tool can find your plugin by asking `importlib.metadata.entry_points(group="mytool.plugins")` (chapter 13 section 11 uses it). It is the same mechanism with a different group name.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw three stages. Stage 1: a pyproject.toml excerpt '[project.scripts] greet = \"greetkit.cli:main\"'. Stage 2: the wheel, with a small file entry_points.txt that holds '[console_scripts] greet = greetkit.cli:main'. Stage 3: a fresh virtual environment where an installer arrow creates a file bin/greet containing 'from greetkit.cli import main; sys.exit(main())' and puts greetkit/ in site-packages. Animate a user typing 'greet Asha' in a terminal and the call going through bin/greet to greetkit.cli.main, printing 'Hello, Asha!'."

## 5. uv build: inside a wheel and an sdist

### 5.1 The build

In the project folder:

```bash
uv build
ls dist
```

```text
Building source distribution...
Building wheel from source distribution...
Successfully built dist/greetkit-0.1.0.tar.gz
Successfully built dist/greetkit-0.1.0-py3-none-any.whl
```

```text
total 8
greetkit-0.1.0-py3-none-any.whl  2897 bytes
greetkit-0.1.0.tar.gz  1726 bytes
```

(Machine-specific: the sizes in bytes.) Read the messages: uv built the **sdist** first, and then built the **wheel from the sdist**. That is deliberate: if the wheel built from the sdist works, then anyone who downloads the sdist can build it too. The two files:

- `greetkit-0.1.0.tar.gz`: the **sdist**, a compressed tar archive;
- `greetkit-0.1.0-py3-none-any.whl`: the **wheel**, a zip archive.

### 5.2 The wheel file name

A wheel's name is five fields separated by hyphens, and the last three are "**tags**" that say where it can be installed:

```text
{distribution}-{version}-{python tag}-{abi tag}-{platform tag}.whl
greetkit       -0.1.0   -py3        -none     -any.whl
```

`py3-none-any` means: pure Python (no compiled code), any Python 3, any operating system. A package with compiled code (chapter 30's Rust, or NumPy) has tags such as `cp311-cp311-manylinux_2_17_x86_64`: Python 3.11 on 64-bit Linux, and then it needs **one wheel per platform**. The real `packaging` parser on two names:

```text
greetkit 0.1.0 () ['py3-none-any']
numpy 2.1.0 () ['cp311-cp311-manylinux2014_x86_64', 'cp311-cp311-manylinux_2_17_x86_64']
```

The second wheel carries two platform tags joined by a dot (a wheel can be valid for several), shown as a set. Problem p003 asks for this parser and its inverse.

```python run
def parse_wheel_name(filename):
    if not filename.endswith(".whl"):
        raise ValueError(f"not a wheel file name: {filename!r}")
    parts = filename[:-4].split("-")
    if len(parts) not in (5, 6):                     # 6 = with an optional build tag
        raise ValueError(f"expected 5 or 6 fields, got {len(parts)}: {filename!r}")
    keys = ["name", "version", "python", "abi", "platform"]
    if len(parts) == 6:
        keys.insert(2, "build")
    return dict(zip(keys, parts))


def make_wheel_name(name, version, python="py3", abi="none", platform="any"):
    return f"{name.replace('-', '_')}-{version}-{python}-{abi}-{platform}.whl"


print(parse_wheel_name("greetkit-0.1.0-py3-none-any.whl"))
print(make_wheel_name("greet-kit", "1.0"))
```
```text
{'name': 'greetkit', 'version': '0.1.0', 'python': 'py3', 'abi': 'none', 'platform': 'any'}
greet_kit-1.0-py3-none-any.whl
```

### 5.3 Inside both archives

A wheel is a zip file and an sdist a tar file, so Python's standard library can list them. This is the helper used for the lab (`zipfile` and `tarfile`, with the size of each file):

```python
import sys
import tarfile
import zipfile
from pathlib import Path

dist = Path(sys.argv[1])
wheel = next(dist.glob("*.whl"))
sdist = next(dist.glob("*.tar.gz"))
with zipfile.ZipFile(wheel) as z:
    print("wheel", wheel.name)
    for info in z.infolist():
        print(f"  {info.file_size:5d}  {info.filename}")
with tarfile.open(sdist) as t:
    print("sdist", sdist.name)
    for member in sorted(t.getmembers(), key=lambda m: m.name):
        if member.isfile():
            print(f"  {member.size:5d}  {member.name}")
```

```text
wheel greetkit-0.1.0-py3-none-any.whl
      0  greetkit/
    211  greetkit/__init__.py
    370  greetkit/cli.py
      0  greetkit/py.typed
      0  greetkit-0.1.0.dist-info/licenses/
    291  greetkit-0.1.0.dist-info/licenses/LICENSE
      0  greetkit-0.1.0.dist-info/
     81  greetkit-0.1.0.dist-info/WHEEL
     45  greetkit-0.1.0.dist-info/entry_points.txt
    653  greetkit-0.1.0.dist-info/METADATA
    619  greetkit-0.1.0.dist-info/RECORD
sdist greetkit-0.1.0.tar.gz
    291  greetkit-0.1.0/LICENSE
    653  greetkit-0.1.0/PKG-INFO
    126  greetkit-0.1.0/README.md
    683  greetkit-0.1.0/pyproject.toml
    668  greetkit-0.1.0/pyproject.toml.orig
    211  greetkit-0.1.0/src/greetkit/__init__.py
    370  greetkit-0.1.0/src/greetkit/cli.py
      0  greetkit-0.1.0/src/greetkit/py.typed
```

(Machine-specific: nothing but sizes.) What is in them:

**The wheel** has the import package `greetkit/` **without** the `src/` folder (that folder exists only in your project), and a `greetkit-0.1.0.dist-info/` folder: `METADATA`, `WHEEL`, `entry_points.txt`, the licence, and `RECORD`. The entries that end in `/` are empty folder entries. There are **no** tests, no `README.md` at the top, and no `pyproject.toml`: the wheel contains what is needed to **run** the package, nothing else.

**The sdist** has the **source**: `pyproject.toml`, `README.md`, `LICENSE`, `src/greetkit/...`, and `PKG-INFO` (the same metadata). It must contain what is needed to **build** again. We also see `pyproject.toml.orig`, a copy of the original file that uv_build keeps next to the one it rewrote (a detail of this backend; other backends differ).

The `WHEEL` file and the `RECORD`, from the real wheel:

```text
--- WHEEL
Wheel-Version: 1.0
Generator: uv 0.13.12
Root-Is-Purelib: true
Tag: py3-none-any

--- RECORD
greetkit/__init__.py,sha256=jvWdCetPUz2WccXNqTiJTfKmtHNSS8gWQ3cWN9jPfPo,211
greetkit/cli.py,sha256=bR3sXqWfHl_pUo2phU6uLLqzjL99fkqkaLBFY2NA1Ek,370
greetkit/py.typed,sha256=47DEQpj8HBSa-_TImW-5JCeuQeRkm5NMpJWZG3hSuFU,0
greetkit-0.1.0.dist-info/licenses/LICENSE,sha256=8iqV05-H8tT3MRd1r-G1IR8q_xdhgCu6jjH2VkOzW3Y,291
greetkit-0.1.0.dist-info/WHEEL,sha256=kiPuyMTIXtn3KwIlb6zIkrxfbMkdQGyzN-kjAsvva48,81
greetkit-0.1.0.dist-info/entry_points.txt,sha256=_4qV4Dlu_p98mcKozXUL_iumP8Zmt0NKXb_CA2GUgXQ,45
greetkit-0.1.0.dist-info/METADATA,sha256=btRq8JHDDNZFM3mmiZHrSTBxamN2FDX47YeKf7Ol6ZA,653
greetkit-0.1.0.dist-info/RECORD,,
```

`WHEEL` says the wheel format version, the tool that built it, whether it goes to `purelib` (`site-packages`) and its **tag**. `RECORD` lists **every file** of the wheel: its path, its hash and its size, and the `RECORD` file itself has no hash (it cannot hash itself). The hash is `sha256=` followed by the digest in **URL-safe base64 without the `=` padding**. We can recompute one with `hashlib` and `base64`:

```python run
import base64
import hashlib


def record_hash(data):
    digest = hashlib.sha256(data).digest()
    return "sha256=" + base64.urlsafe_b64encode(digest).rstrip(b"=").decode()


data = b"def hello():\n    return 'hi'\n"
print(record_hash(data), len(data))
print(record_hash(b""))
```
```text
sha256=SbaloDaxZla-C0e8wtHd53g0KsA_alAJ4Xe14wEVH-Q 29
sha256=47DEQpj8HBSa-_TImW-5JCeuQeRkm5NMpJWZG3hSuFU
```

The second line is the hash of an empty file: it is the entry for `greetkit/py.typed` in the real RECORD above (`sha256=47DEQpj8HBSa-_TImW-5JCeuQeRkm5NMpJWZG3hSuFU`, size 0). Section 10 builds a complete wheel with it.

What is `RECORD` for? The installer uses it to remember **which files belong to the package**, so that `uninstall` removes exactly those and nothing else. It is also a record of what was meant to be installed. One thing it is **not**: a security check at install time. Installers do **not** compare the files with the hashes in `RECORD` (section 10.4 tests this). The protection against a changed download is the **hash of the whole file** that the index publishes, checked by `pip install --require-hashes` and by lock files (chapter 25).

### 5.4 Which files ship?

What is shipped is decided by the **backend**, by rules and patterns. We added four files to the project that **should not** be part of a release: a test file, a note in `docs/`, a scratch file inside the package, and a `.env` file with a (fake) secret. Then we built again:

```bash
mkdir tests docs
printf 'notes\n' > docs/notes.md
printf 'secret scratch\n' > src/greetkit/scratch_notes.txt
printf 'TOKEN=not-a-real-token\n' > .env
uv build --out-dir dist2
```

```text
wheel greetkit-0.1.0-py3-none-any.whl
      0  greetkit/
    211  greetkit/__init__.py
    370  greetkit/cli.py
      0  greetkit/py.typed
     15  greetkit/scratch_notes.txt
      0  greetkit-0.1.0.dist-info/licenses/
    291  greetkit-0.1.0.dist-info/licenses/LICENSE
      0  greetkit-0.1.0.dist-info/
     81  greetkit-0.1.0.dist-info/WHEEL
     45  greetkit-0.1.0.dist-info/entry_points.txt
    653  greetkit-0.1.0.dist-info/METADATA
    700  greetkit-0.1.0.dist-info/RECORD
sdist greetkit-0.1.0.tar.gz
    291  greetkit-0.1.0/LICENSE
    653  greetkit-0.1.0/PKG-INFO
    126  greetkit-0.1.0/README.md
    683  greetkit-0.1.0/pyproject.toml
    668  greetkit-0.1.0/pyproject.toml.orig
    211  greetkit-0.1.0/src/greetkit/__init__.py
    370  greetkit-0.1.0/src/greetkit/cli.py
      0  greetkit-0.1.0/src/greetkit/py.typed
     15  greetkit-0.1.0/src/greetkit/scratch_notes.txt
```

With the defaults of `uv_build`: the `tests/` and `docs/` folders and the `.env` file are **not** shipped (they are outside the module and are not part of what the backend includes), but `scratch_notes.txt` **is**, in both archives, because it is **inside the package folder**, and everything in the package folder ships. Other backends have other defaults (some include tests in the sdist, for example), so the rule is: **after every change to the layout, list the archive and read it.** Never assume.

To keep a file inside the package out, tell the backend. For `uv_build`, in `pyproject.toml`:

```toml

[tool.uv.build-backend]
source-exclude = ["**/scratch_notes.txt"]
wheel-exclude = ["**/scratch_notes.txt"]
```

```bash
uv build --out-dir dist3
```

```text
wheel greetkit-0.1.0-py3-none-any.whl
      0  greetkit/
    211  greetkit/__init__.py
    370  greetkit/cli.py
      0  greetkit/py.typed
      0  greetkit-0.1.0.dist-info/licenses/
    291  greetkit-0.1.0.dist-info/licenses/LICENSE
      0  greetkit-0.1.0.dist-info/
     81  greetkit-0.1.0.dist-info/WHEEL
     45  greetkit-0.1.0.dist-info/entry_points.txt
    653  greetkit-0.1.0.dist-info/METADATA
    619  greetkit-0.1.0.dist-info/RECORD
sdist greetkit-0.1.0.tar.gz
    291  greetkit-0.1.0/LICENSE
    653  greetkit-0.1.0/PKG-INFO
    126  greetkit-0.1.0/README.md
    791  greetkit-0.1.0/pyproject.toml
    776  greetkit-0.1.0/pyproject.toml.orig
    211  greetkit-0.1.0/src/greetkit/__init__.py
    370  greetkit-0.1.0/src/greetkit/cli.py
      0  greetkit-0.1.0/src/greetkit/py.typed
```

The scratch file is gone from **both** archives (`source-exclude` for the sdist, `wheel-exclude` for the wheel; other backends have their own spellings, such as `MANIFEST.in` for setuptools). A pattern language does the matching. The Python standard library has a simple one, `fnmatch`, with `*` for "anything" and `?` for one character:

```python run
from fnmatch import fnmatch


def select_files(files, include, exclude):
    """Files that match an include pattern and no exclude pattern, sorted."""
    chosen = []
    for path in files:
        if any(fnmatch(path, pattern) for pattern in include) and not any(
            fnmatch(path, pattern) for pattern in exclude
        ):
            chosen.append(path)
    return sorted(chosen)


files = ["src/greetkit/__init__.py", "src/greetkit/cli.py", "src/greetkit/scratch_notes.txt",
         "tests/test_hello.py", "README.md", ".env"]
print(select_files(files, ["src/*", "README.md"], ["*scratch*"]))
print(select_files(files, ["*"], [".env", "tests/*"]))
```
```text
['README.md', 'src/greetkit/__init__.py', 'src/greetkit/cli.py']
['README.md', 'src/greetkit/__init__.py', 'src/greetkit/cli.py', 'src/greetkit/scratch_notes.txt']
```

Notice that **excludes win**: a file that matches an include and an exclude is left out. The real `fnmatch` `*` also matches `/`, which is looser than most build tools (where `**` is needed to cross folders); problem p009 states its own rule exactly.

### 5.5 Never ship secrets

A `.env` file, a token, a private key, a local database: if it is inside the files the backend picks, it **is published**, on a public index, forever (section 7). The habit: list the archives after every build (section 5.3), and keep secrets **outside** the package folder (and in `.gitignore`).

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw a project folder tree on the left with these files: pyproject.toml, README.md, LICENSE, src/greetkit/{__init__.py, cli.py, py.typed, scratch_notes.txt}, tests/test_hello.py, docs/notes.md, .env. Draw two filters on the right. The wheel filter keeps only src/greetkit/* (without src/), the LICENSE and a generated greetkit-0.1.0.dist-info/ folder (METADATA, WHEEL, entry_points.txt, RECORD). The sdist filter keeps pyproject.toml, README.md, LICENSE, src/greetkit/* and PKG-INFO. Mark scratch_notes.txt in red as 'ships by accident: inside the package', and show the exclude setting removing it. Mark tests, docs and .env as 'not shipped by default'."

> **Predict the output.** You add a file `src/greetkit/data/words.txt` that your code reads at run time. Is it in the wheel, and would the code work after `pip install`? What single check proves it?

<details><summary>Answer</summary>

With these backend defaults it **is** in the wheel, because it lives inside the package folder (that is the rule we just saw with `scratch_notes.txt`). To be sure for your backend, list the wheel. The code must also **find** it after installation: use `importlib.resources.files("greetkit") / "data" / "words.txt"`, not a path relative to your project folder (the installed package is in `site-packages`, and there is no `src/`). The proof is the **clean install test** of section 4.2: install the wheel in a new environment and run the code from another folder.

</details>

## 6. Checking a build

### 6.1 twine check

**`twine`** is the standard tool for uploading, and it also has a `check` command that checks the **metadata** of the built files, mainly that the long description will render on the project page. Run it without installing anything, with `uvx` (chapter 25):

```bash
uvx twine check dist/*
```

```text
Checking dist/greetkit-0.1.0-py3-none-any.whl: PASSED
Checking dist/greetkit-0.1.0.tar.gz: PASSED
```

Both files `PASSED`. A project page is built from the README. When the README is in reStructuredText (`readme = "README.rst"`) and contains an error, the check catches it. We built a throwaway project with a broken `.rst` file:

```bash
uvx twine check dist/*
```

```text
Checking dist/badrst-0.1.0-py3-none-any.whl: FAILED
ERROR    `long_description` has syntax errors in markup and would not be
         rendered on PyPI.
         line 4: Error: Unknown directive type "unknown-directive".

         .. unknown-directive:: nothing
Checking dist/badrst-0.1.0.tar.gz: FAILED
ERROR    `long_description` has syntax errors in markup and would not be
         rendered on PyPI.
         line 4: Error: Unknown directive type "unknown-directive".

         .. unknown-directive:: nothing
```

The tool tells you **the line** and what is wrong, and the exit code is 1, so a script or a CI job (chapter 29) stops. Without this check, PyPI would accept the upload and show a **plain-text** page where your formatting should be, and you could not fix it without a new version (section 7).

### 6.2 The clean install test, again

`twine check` reads files. The **clean install test** (section 4.2) tests behaviour: a new environment, the wheel only, run from another folder. It catches the mistakes that checks cannot see: a missing file, an import that worked only because your project folder was on the path, a dependency that you forgot to list. Make it a habit, and run both before every upload.

One more cheap check is to **build the wheel from the sdist** (`uv build` does it for you, section 5.1), because the sdist is what the people on unusual platforms will use.

### 6.3 A pre-upload checklist

Before the upload (section 7), in this order:

1. The version is **new** (never used on the index) and follows section 2.
2. `uv build` finishes without errors, and you **list** both archives (section 5.3).
3. No secrets, scratch files or personal data in the lists (section 5.5), and `authors` is what you want the world to see.
4. `uvx twine check dist/*` says `PASSED` for both.
5. The clean install test works in a new environment, from a different folder.
6. The tests pass (chapter 19) and the changelog has an entry for this version (section 8).

## 7. TestPyPI, PyPI, tokens and immutable releases

This section describes what you do **yourself**. This course never uploads anything to an index, and the chapter shows **no output** for the steps below: nothing was run.

### 7.1 Two indexes

| | **PyPI** (`pypi.org`) | **TestPyPI** (`test.pypi.org`) |
|---|---|---|
| Purpose | the real index that everyone uses | a practice copy for trying the upload |
| Account | its own | its **own, separate** account |
| Packages | permanent | may be cleaned up at any time |
| Install from it | `pip install name` | needs `--index-url https://test.pypi.org/simple/` (and `--extra-index-url` for dependencies, which TestPyPI may not have) |

**Practise on TestPyPI first.** Use a project name that is yours and not important; remember that the **name** you take there is not reserved on the real PyPI, and the other way round.

### 7.2 Releases are immutable

This is the rule that shapes everything: **once a file with a given version has been uploaded, that version can never be uploaded again**, even if you delete the release. A different file for the same version is refused. You can **yank** a release (it stays, but installers avoid it unless the version is pinned exactly) or delete it from the index, but the **number is used for good**.

Why? Because thousands of people may have locked that version and its **hash** (chapter 25). If a version could change, a lock file could not mean anything, and an attacker who takes over an account could swap code that people already trust. So the cost of a mistake is a **new version number**: you fixed a typo in the README after uploading `1.0.0`? Release `1.0.1`. This is why the list of section 6.3 exists, and why section 5.5 matters. Immutability in short:

| You uploaded `1.0.0` with a mistake | What you can do |
|---|---|
| a bug | release `1.0.1` with the fix |
| a wrong README or metadata | release `1.0.1` (or a `.post1` for packaging-only fixes) |
| a leaked secret | **revoke the secret at its source first** (it is public); then release a new version, and yank the bad one |
| the wrong version number | release the right one; yank the wrong one if it misleads |

### 7.3 Tokens and trusted publishing

To upload, the index must know who you are. Two ways:

- An **API token**, created in your account settings, limited (at least at first) to one project. You give it to the upload tool as a password, with the user name `__token__`. A token is a **secret**: never write it in a file in your repository, in a README, in a chat message, or in a build log. If it leaks, revoke it at once.
- **Trusted publishing**: instead of a long-lived secret, you tell PyPI "the workflow `release.yml` of the repository `you/greetkit` on GitHub may publish this project". The workflow proves who it is with a short-lived identity token that GitHub creates for each run, so **there is no secret to steal**. This is the method to prefer once releases are done by an automated workflow (chapter 29 builds that workflow).

The upload command itself, which you run with **your** token, **not shown run here**:

```text
uv publish --publish-url https://test.pypi.org/legacy/ dist/*
```

(Or `uvx twine upload --repository testpypi dist/*`.) Then install it in a clean environment, **from TestPyPI**, and check the version. That is lab problem p012. Never publish a name or code that you do not own, or that pretends to be someone else's project.

> **Predict the output.** You uploaded `2.0.0` and notice a typo in the README. You delete the release in the web page, fix the typo, build, and upload `2.0.0` again. What happens?

<details><summary>Answer</summary>

The upload is **refused**: even a deleted version number can never be used again. The fix is to bump the version (`2.0.1`) and upload that. (Deleting is mostly useful to hide a release that should not exist, such as one with a leaked secret, after you have revoked the secret.)

</details>

## 8. Changelog and release checklist

### 8.1 The changelog

A **changelog** is a file, `CHANGELOG.md`, that tells your users what changed in each version. It is for **people** (not a dump of `git log`). The common format ("Keep a Changelog", `keepachangelog.com`) groups entries under the version and date, newest first:

```markdown
# Changelog

## [Unreleased]

## [0.2.0] - 2026-12-10
### Added
- `hello()` takes a `greeting` argument.
### Changed
- **Breaking:** `hello()` now returns text without a trailing newline.
### Fixed
- `greet --version` printed the wrong name.

## [0.1.0] - 2026-12-03
- First release.
```

Each entry is written when the change is made (under `[Unreleased]`), and the heading is turned into a version at release time. The changelog is also **the evidence for the version number**: a "Breaking" entry means a major bump (or the minor bump of the 0.x convention), "Added" means minor, and only "Fixed" means patch. Section 2.3's `next_version` is exactly that rule.

### 8.2 The release routine

A release is a routine, and routines should be written down:

1. Check the working tree is clean and on `main`, with all tests green (chapters 19 and 26).
2. Decide the version from the changelog (section 2.3), and move `[Unreleased]` under the new heading.
3. Set the version: `uv version 0.2.0` (or edit `pyproject.toml`).
4. Commit with a message like `Release 0.2.0`, and **tag** it: `git tag v0.2.0` (chapter 27). The tag lets anyone find the exact code of a release.
5. Build, list, check, clean-install (sections 5 and 6).
6. Upload (section 7), preferably from a workflow (chapter 29).
7. Push the commit and the tag; open the project page and check how it looks; install the release from the index in a clean environment.
8. Start the next `[Unreleased]` section.

> **Try it.** A change list for the next release says: "fixed a typo in an error message", "added the `--shout` option", "removed the old `--loud` option". Your project is at `1.3.2`. What is the next version, and which sentence of the changelog should be in bold?

<details><summary>Answer</summary>

Removing an option is a **breaking change**, so the biggest change is breaking and the next version is **`2.0.0`** (not `1.4.0`). The sentence about `--loud` goes under "Changed" or "Removed" and should start with **Breaking:** so that readers see it before upgrading. The new option and the typo fix ride along in the same release.

</details>

## 9. Common traps

### 9.1 Comparing versions as strings

`"1.10" < "1.2"` is `True`. Parse them (section 2.2) or use `packaging.version.Version`.

### 9.2 Reusing a version number

After an upload, the number is gone for good (section 7.2). Bump it even for a one-character README fix.

### 9.3 Shipping what you did not mean to

A scratch file inside the package folder ships; a `.env` file near it may. List every archive after each build (section 5.3).

### 9.4 Publishing your real name and e-mail by accident

`uv init` copies the git identity into `authors`. Look at the metadata before the first upload, and use the public address you want to be known by.

### 9.5 A version in two places

A `version` in `pyproject.toml` and a `__version__ = "..."` in the code drift apart. Keep one source and read it with `importlib.metadata.version(...)` (section 4.2).

### 9.6 Relying on files outside the package

Code that opens `../data/words.txt` works in your project folder and fails after installation. Put data **inside** the package, read it with `importlib.resources`, and run the clean install test.

### 9.7 Testing only in your source folder

The src layout (chapter 13, section 16.1) exists to catch missing-file mistakes. The clean install test (section 4.2) is the real proof: a new environment, the built wheel, a different folder.

### 9.8 A leaked token

A token in a repository, a log or a chat message is public. **Revoke it first**, then clean up. Prefer trusted publishing (section 7.3) so that no long-lived token exists.

### 9.9 Believing `RECORD` protects the install

The installer does not check the files against `RECORD` (section 10.4). Integrity comes from the hash of the whole download, in lock files and `--require-hashes`.

### 9.10 Skipping TestPyPI

A first upload to the real index is the wrong place to learn what the tools do. Practise with a throwaway name on TestPyPI.

## 10. Project: build a wheel by hand

**Goal.** A wheel is **just a zip file with rules**. To see that, you will write the builder yourself: a function `make_wheel(files, name, version)` that returns the bytes of a valid wheel, and then you will let a real installer install it.

### 10.1 The rules

A minimal pure-Python wheel needs:

1. the **package files**, at the top level of the zip (`tinyhello/__init__.py`);
2. a folder `{name}-{version}.dist-info/` with three files: `METADATA` (at least `Metadata-Version`, `Name`, `Version`), `WHEEL` (at least `Wheel-Version`, `Generator`, `Root-Is-Purelib`, `Tag`) and `RECORD`;
3. `RECORD` lists every file with `path,sha256=<hash>,<size>`, and the line `{dist-info}/RECORD,,` for itself, with no hash and no size.

The hash helper is the one of section 5.3 (`record_hash`). The file name must match: `tinyhello-0.0.1-py3-none-any.whl`.

### 10.2 The builder

```python run
import io
import zipfile


def make_wheel(files, name, version):
    """files: {path in the wheel: text}. Returns the bytes of a wheel."""
    dist_info = f"{name}-{version}.dist-info"
    contents = {path: text.encode() for path, text in files.items()}
    contents[f"{dist_info}/METADATA"] = (
        f"Metadata-Version: 2.1\nName: {name}\nVersion: {version}\n"
    ).encode()
    contents[f"{dist_info}/WHEEL"] = (
        "Wheel-Version: 1.0\nGenerator: handmade\nRoot-Is-Purelib: true\nTag: py3-none-any\n"
    ).encode()
    lines = [f"{path},{record_hash(data)},{len(data)}" for path, data in contents.items()]
    lines.append(f"{dist_info}/RECORD,,")
    contents[f"{dist_info}/RECORD"] = ("\n".join(lines) + "\n").encode()
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as wheel:
        for path, data in contents.items():
            wheel.writestr(path, data)
    return buffer.getvalue()


package = {"tinyhello/__init__.py": "def hello():\n    return 'hi from a hand-made wheel'\n"}
wheel_bytes = make_wheel(package, "tinyhello", "0.0.1")

with zipfile.ZipFile(io.BytesIO(wheel_bytes)) as wheel:
    for name in wheel.namelist():
        print(name)
    print(wheel.read("tinyhello-0.0.1.dist-info/RECORD").decode())
```
```text
tinyhello/__init__.py
tinyhello-0.0.1.dist-info/METADATA
tinyhello-0.0.1.dist-info/WHEEL
tinyhello-0.0.1.dist-info/RECORD
tinyhello/__init__.py,sha256=itTa3_2NbxOorf_E2MIp6fCoqtTdcAZXbXPbhGBxbjU,52
tinyhello-0.0.1.dist-info/METADATA,sha256=xXdeoAf1rqaxe-zRTAXLTjUYO9GCalGgZ3t0KRJbJ-Q,53
tinyhello-0.0.1.dist-info/WHEEL,sha256=62ahktaG990KeRzT5tpkVLloswHad2grjqFQaDkg9rM,79
tinyhello-0.0.1.dist-info/RECORD,,
```

### 10.3 Test it with your own checker, and with a real installer

First, our own check, in the way the problem's tests do it: open the zip, and recompute every hash from the contents:

```python run
def verify_wheel(wheel_bytes):
    problems = []
    with zipfile.ZipFile(io.BytesIO(wheel_bytes)) as wheel:
        names = wheel.namelist()
        record_name = next(n for n in names if n.endswith(".dist-info/RECORD"))
        listed = {}
        for line in wheel.read(record_name).decode().splitlines():
            path, digest, size = line.rsplit(",", 2)
            listed[path] = (digest, size)
        for name in names:
            if name == record_name:
                if listed.get(name) != ("", ""):
                    problems.append("RECORD must list itself without hash or size")
                continue
            data = wheel.read(name)
            if listed.get(name) != (record_hash(data), str(len(data))):
                problems.append(f"bad or missing RECORD line for {name}")
        for path in listed:
            if path not in names:
                problems.append(f"RECORD lists a file that is not in the wheel: {path}")
    return problems


print(verify_wheel(wheel_bytes))
```
```text
[]
```

An empty list: every file of the zip is in `RECORD` with the right hash and size. Now write the file to disk and give it to a real installer, in a new environment:

```bash
uv venv venv2
uv pip install --python venv2/bin/python tinyhello-0.0.1-py3-none-any.whl
venv2/bin/python -c "import tinyhello; print(tinyhello.hello())"
```

```text
Using Python 3.11.18 environment at: /home/you/pkglab/venv2
Resolved 1 package in 1ms
Prepared 1 package in 2ms
Installed 1 package in 0.54ms
 + tinyhello==0.0.1 (from file:///home/you/pkglab/handwheel/tinyhello-0.0.1-py3-none-any.whl)
```

```text
hi from a hand-made wheel
```

The installer accepted the hand-made wheel and the code runs. It also recorded the installed files, from our `RECORD`, plus some files that it adds itself:

```text
Using Python 3.11.18 environment at: /home/you/pkglab/venv2
Name: tinyhello
Version: 0.0.1
Location: /home/you/pkglab/venv2/lib/python3.11/site-packages
Requires:
Required-by:
Files:
  tinyhello-0.0.1.dist-info/INSTALLER
  tinyhello-0.0.1.dist-info/METADATA
  tinyhello-0.0.1.dist-info/RECORD
  tinyhello-0.0.1.dist-info/REQUESTED
  tinyhello-0.0.1.dist-info/WHEEL
  tinyhello-0.0.1.dist-info/direct_url.json
  tinyhello-0.0.1.dist-info/uv_cache.json
  tinyhello/__init__.py
```

(Machine-specific: the paths.) A wheel is that simple. A real build backend adds the tags, the entry points, the licence and the folder entries, and calculates it all for you.

### 10.4 Does the installer check the hashes?

We changed the text in `tinyhello/__init__.py` **without** updating `RECORD`, in a wheel with the same name, and installed that one:

```text
Using Python 3.11.18 environment at: /home/you/pkglab/venv2
Resolved 1 package in 0.98ms
Prepared 1 package in 2ms
Installed 1 package in 0.26ms
 + tinyhello==0.0.1 (from file:///home/you/pkglab/handwheel/t/tinyhello-0.0.1-py3-none-any.whl)
```

```text
HACKED from a hand-made wheel
```

The wrong content **was installed and ran**: neither uv nor pip (we also tried it) compares the files of a wheel with the hashes in `RECORD` at install time. So `RECORD` is a **list of what to remove when you uninstall**, plus a record of what was meant to be installed. The integrity of a download comes from the hash of the whole file, which the index publishes and which lock files and `--require-hashes` check (section 5.3). Problem p013 asks you to write `make_wheel` with a test suite that checks the structure and recomputes every hash itself.

> **Try it.** Add an entry point to your `make_wheel`: a parameter `scripts` (a dict such as `{"hello": "tinyhello:hello"}`) that writes `{dist_info}/entry_points.txt` with a `[console_scripts]` section. What else must you change so that the wheel stays valid?

<details><summary>Answer</summary>

Write the file as text like

```text
[console_scripts]
hello = tinyhello:hello
```

and add it to `contents` **before** the `RECORD` lines are built, so that it gets its own line in `RECORD` (with its hash and size). Nothing else changes: the installer reads `entry_points.txt` and creates the `hello` launcher, as in section 4.2. The order matters: `RECORD` must be built last, from everything else.

</details>

## Summary

- A **release** is a name, a version, two archives (wheel and sdist) and metadata. Everything up to the upload can be repeated; the **upload cannot be undone**.
- **PEP 440** orders versions: `dev < a < b < rc < final < post`; `1.0 == 1.0.0`; `1.10 > 1.2`; compare parsed versions, never strings. `packaging.version.Version` does it for you.
- **SemVer** gives meaning: **major** for breaking changes, **minor** for compatible features, **patch** for fixes; lower parts reset to 0; the biggest change wins; before 1.0 a breaking change bumps the minor number by convention. `uv version --bump ...` calculates it.
- `[project]` metadata (name, version, description, readme, requires-python, SPDX `license`, authors, urls) becomes the `METADATA` file. The build checks the fields; **check what personal data goes in `authors`**. Project names are normalised: case-insensitive, runs of `-_.` equal one `-`.
- `[project.scripts]` (`greet = "greetkit.cli:main"`) is stored as `entry_points.txt`; the **installer** creates the command. The **clean install test** (new environment, built wheel, other folder) is the real proof.
- `uv build` makes the sdist, then the wheel from it. A wheel name is `name-version-python-abi-platform.whl`; `py3-none-any` is pure Python. List both archives after each build: everything inside the package folder ships, and secrets must stay outside. Use the backend's exclude settings.
- The wheel's `RECORD` lists every file with `sha256=<urlsafe base64, no padding>` and the size; installers do **not** verify it at install time. Download integrity comes from index hashes, `--require-hashes` and lock files.
- `uvx twine check dist/*` checks the metadata and the README rendering. Practise on **TestPyPI** (a separate account). **Versions are immutable**: a mistake costs a new version. Prefer **trusted publishing** over long-lived tokens; never put a token anywhere public.
- Keep a **changelog** for people, write the **release routine** down, and tag the release in git.
- A wheel is a zip with rules: package files, a `dist-info` folder with `METADATA`, `WHEEL` and `RECORD`.

## Checklist

Tick each one only when you can do it **without looking**.

- [ ] I can sort `1.0rc1`, `1.0`, `1.0.post1`, `1.0.dev3` and `1.10` by hand, and say why `1.10` is after `1.2`.
- [ ] I can choose the next version for a list of changes, including the 0.x convention.
- [ ] I can name the `[project]` fields that a release needs and the ones that make it trustworthy.
- [ ] I can say how `Foo_Bar` is normalised, and what the wheel file name looks like.
- [ ] I can write a `[project.scripts]` entry and say who creates the command and when.
- [ ] I can run `uv build`, list the wheel and the sdist with `zipfile` and `tarfile`, and say what each contains.
- [ ] I can keep a scratch file or a secret out of a release.
- [ ] I can read a `RECORD` line and recompute its hash.
- [ ] I can run `twine check` and the clean install test, and say what each catches.
- [ ] I can explain why a version number can never be reused, and what to do after a mistake.
- [ ] I can explain the difference between a token and trusted publishing.
- [ ] I can build a valid wheel with the standard library only.

## Further reading

- The Python Packaging User Guide (packaging.python.org): "Packaging Python Projects", "Writing your `pyproject.toml`", the specification pages for the **version specifier** (PEP 440), **binary distribution format** (wheel, RECORD), **core metadata**, **entry points** and **name normalisation** (PEP 503).
- The uv documentation (docs.astral.sh/uv): "Building and publishing a package" and the `uv_build` backend settings. Option names change between versions, so read the page for your version.
- PyPI help pages (pypi.org/help): trusted publishers, API tokens, yanking releases. TestPyPI is at test.pypi.org.
- Semantic Versioning (semver.org) and Keep a Changelog (keepachangelog.com).
- core.13 sections 15 to 17 (what you already know about wheels and the src layout), core.25 (uv), core.26 (checks before a commit), core.27 section 6 (git tags and history), core.29 (running the build and the upload in CI), core.30 (compiled wheels and the platform tags).
