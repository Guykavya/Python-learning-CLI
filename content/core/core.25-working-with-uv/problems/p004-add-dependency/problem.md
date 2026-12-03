# Model `uv add` on a dependency list

When you run `uv add "requests>=2.31,<3"`, uv edits the `dependencies` list in `pyproject.toml`:

- if the package is **already there**, its entry is **replaced** (never listed twice);
- otherwise the new spec is added;
- the list stays **sorted** by package name.

The same package can be written in several ways. `Typing_Extensions` and `typing-extensions` are one
package (lower case; every run of `-`, `_` and `.` is one `-`), so compare names in that normalised form.

Copy `starter.py` to `solution.py` and write `add_dependency(deps, spec)`:

- `deps` is a list of spec strings, `spec` is the new spec string;
- return a **new** list; the list that was passed in must not change;
- sort by normalised name (the specs themselves are kept exactly as written).

A helper `requirement_name(spec)` is already in `starter.py` (the same idea as the previous
problem). A spec's name ends at the first character that is not a letter, digit, `-`, `_` or `.`.

**Example**

```python
deps = ["requests>=2.31", "six==1.17.0"]
add_dependency(deps, "Django==5.0")      # ['Django==5.0', 'requests>=2.31', 'six==1.17.0']
add_dependency(deps, "requests>=2.32,<3")  # ['requests>=2.32,<3', 'six==1.17.0']
deps                                     # still ['requests>=2.31', 'six==1.17.0']
```
