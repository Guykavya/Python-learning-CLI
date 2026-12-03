# Names inside dependency specs

Each entry of `dependencies` is a **spec**: a package name, optionally followed by extras, a version
range and an environment marker.

| Spec | Name part |
|---|---|
| `requests>=2.31,<3` | `requests` |
| `Django==5.0` | `Django` |
| `pytest[cov]>=8` | `pytest` (extra `cov`) |
| `numpy ; python_version>='3.11'` | `numpy` (marker after `;`) |

Tools compare names in a **normalised** form: lower case, and every run of `-`, `_` and `.`
becomes a single `-`. So `Typing_Extensions` and `typing.extensions` and `typing-extensions` are one
package.

Copy `starter.py` to `solution.py` and write two functions.

1. `requirement_name(spec)` returns the normalised name of one spec.
2. `dependency_names(text)` takes the text of a `pyproject.toml` (use `tomllib.loads`) and returns a
   **sorted list** of the normalised names in `[project] dependencies`. If there is no
   `dependencies` key, return `[]`.

A package name consists of letters, digits, `-`, `_` and `.`. The name ends at the first other
character (a space, `[`, `;`, or the first character of the version operator such as `=`, `<`, `>`, `!`, `~`).

**Example**

```python
requirement_name("pytest[cov]>=8")             # 'pytest'
requirement_name("Typing_Extensions>=4")       # 'typing-extensions'
requirement_name("numpy ; python_version>='3.11'")   # 'numpy'

text = '[project]\nname = "x"\ndependencies = ["requests>=2", "Django==5.0"]\n'
dependency_names(text)                         # ['django', 'requests']
```
