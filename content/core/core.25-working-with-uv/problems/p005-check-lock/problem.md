# Does the lock satisfy `pyproject.toml`?

`uv sync --locked` stops with an error when `uv.lock` no longer matches `pyproject.toml`. Here is a
small model of that check.

- `deps` is a list of dependency specs. Each is a package name, optionally followed by one or more
  conditions separated by commas. A condition is one of `==`, `>=` or `<` followed by a version
  such as `2.31` or `1.0.2`. A spec with no condition (`six`) only needs the package to be locked.
  There are no extras and no markers.
- `locked` is a dict from package name to exact version string, like the content of `uv.lock`.
  Its keys are already normalised (lower case, `-`).

Copy `starter.py` to `solution.py` and write `check_lock(deps, locked)`. It returns a **sorted list
of normalised package names** whose spec is **not satisfied**: the package is missing from `locked`,
or its locked version breaks one of the conditions. If everything is fine, return `[]`.

Rules:

- Compare versions as **tuples of integers**: `"2.31.0"` is `(2, 31, 0)`. (As text, `"2.9" > "2.31"`,
  which is wrong.)
- Trailing zeros do not matter: `2.0` equals `2.0.0`, and `3.0` is not below `3`.
- Spec names are compared in normalised form: lower case, with `_` and `.` turned into `-`.
- `==` needs an equal version, `>=` an equal or greater one, `<` a strictly smaller one. **All** the
  conditions of a spec must hold.

**Example**

```python
deps = ["requests>=2.31,<3", "six==1.17.0", "rich>=13", "Typing_Extensions"]
locked = {"requests": "2.34.2", "six": "1.16.0", "typing-extensions": "4.12.2"}
check_lock(deps, locked)    # ['rich', 'six']
```

`rich` is not locked at all, and `six` is locked at `1.16.0` but the spec wants exactly `1.17.0`.
`requests` is fine (`2.34.2` is at least `2.31` and below `3`).
