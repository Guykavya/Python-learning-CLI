# Project: a workflow generator

One function, one policy, many repositories: a generator keeps the CI of many projects the same (chapter section 9). Write

```python
make_workflow(spec)
```

It builds a **least-privilege CI workflow** as a plain dict (the shape YAML turns into) from a small `spec` dict.

**The spec keys.**

| Key | Meaning | Default |
|---|---|---|
| `python` | **required**, a non-empty list of Python versions, each a **string** such as `"3.13"` | none |
| `os` | list of runner labels, such as `["ubuntu-latest", "windows-latest"]` (not empty) | `["ubuntu-latest"]` |
| `commands` | list of shell commands, run in order after the install (not empty) | `["uv run pytest -q"]` |
| `name` | the workflow name | `"CI"` |
| `branches` | branches whose pushes run the workflow | `["main"]` |

**The result.** A dict with exactly this shape (the key `"on"` is the **text** `"on"`):

```python
{
    "name": <name>,
    "on": {"push": {"branches": <branches>}, "pull_request": None},
    "permissions": {"contents": "read"},
    "jobs": {"test": {
        "name": "Python ${{ matrix.python }}" + (" on ${{ matrix.os }}" if more than one os else ""),
        "runs-on": "${{ matrix.os }}" if more than one os else <the one os>,
        "strategy": {"fail-fast": False, "matrix": <matrix>},
        "steps": [
            {"uses": "actions/checkout@v5"},
            {"uses": "astral-sh/setup-uv@v6",
             "with": {"enable-cache": True, "python-version": "${{ matrix.python }}"}},
            {"run": "uv sync --locked"},
            ... then one {"run": command} for each command, in order ...
        ],
    }},
}
```

The **matrix** is `{"python": <versions>}` when there is one operating system, and `{"os": <os list>, "python": <versions>}`
(in this key order) when there are several. The generator must **copy** the lists it is given: changing the result must
not change the spec, and the spec is never changed.

**What the generator refuses** (`ValueError`, with a message that says why):

- `python` missing, not a list, or an empty list (an empty matrix makes no jobs; and a bare text `"3.12"` is not a list of
  versions);
- a version that is **not a string** (`3.10` as a number is `3.1`, chapter section 3.2; also `3` or `None`);
- `os` given but empty, or not a list of strings;
- `commands` given but empty, or not a list of strings;
- a command that **prints a secret**: it contains `echo`, then on the same line `${{ secrets.` (spaces optional).

The tests run **their own copy of the chapter's linter** on your result (it must find nothing), expand the matrix with
the rule of problem p001 and check its size, and check the permissions, the pinned actions (tags, never `@main`), the
`python-version` of the setup step, and that the versions stay strings.

**Example**

```python
wf = make_workflow({"python": ["3.11", "3.13"], "os": ["ubuntu-latest", "windows-latest"],
                    "commands": ["uv run ruff check", "uv run pytest -q"]})
wf["permissions"]                  # {'contents': 'read'}
wf["jobs"]["test"]["strategy"]["matrix"]
# {'os': ['ubuntu-latest', 'windows-latest'], 'python': ['3.11', '3.13']}      -> 4 jobs
make_workflow({"python": []})      # ValueError
make_workflow({"python": [3.10]})  # ValueError
```
