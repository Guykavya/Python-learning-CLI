# Fix: which hooks run?

pre-commit runs a hook only on the files of the commit that the hook **accepts** (chapter section 8.2). A hook
may have three optional filters:

- `files`: a regular expression; the path must match it, searched **anywhere** in the path (`re.search`).
- `exclude`: a regular expression; a path that matches it is **skipped**.
- `types`: a list such as `["python"]`; the path must have one of these types. The type of a file is
  `"python"` for `.py`, `"yaml"` for `.yaml` and `.yml`, `"markdown"` for `.md`, and `"text"` for everything else.

A hook **runs** when at least one changed file passes **all** of its filters (a missing filter passes every file).
A commit with no changed files runs no hook.

`hooks_to_run(hooks, changed_files)` takes `hooks`, a list of dicts like
`{"id": "ruff-check", "types": ["python"], "exclude": "^migrations/"}`, and a list of changed paths. It returns the
**ids** of the hooks that run, in the order of the config.

The function below is **wrong**. It has three bugs. Find them with the tests and fix them.

```python
def hooks_to_run(hooks, changed_files):
    ids = []
    for hook in hooks:
        pattern = hook.get("files")
        for path in changed_files:
            if pattern is None or path == pattern:
                ids.append(hook["id"])
                break
    return ids
```

**Example**

```python
hooks = [
    {"id": "trailing-whitespace"},
    {"id": "ruff-check", "types": ["python"], "exclude": "^migrations/"},
    {"id": "check-yaml", "types": ["yaml"]},
]
hooks_to_run(hooks, ["app.py", "migrations/0001.py"])    # ["trailing-whitespace", "ruff-check"]
hooks_to_run(hooks, ["migrations/0001.py"])              # ["trailing-whitespace"]
```
