# Fix: fill in `${{ }}` expressions

Before a step runs, GitHub replaces each `${{ ... }}` marker by the value it names, looked up in a **context**
(chapter section 3.3). The context is a nested dict, for example

```python
context = {"matrix": {"python": "3.12", "os": "ubuntu-latest"},
           "github": {"ref": "refs/heads/main", "event": {"pull_request": {"number": 7}}}}
```

`expand_expression(text, context)` must return `text` with every marker replaced by `str(value)`. The rules:

- A marker is `${{`, then a **dotted path** (`matrix.python`, `github.event.pull_request.number`), then `}}`. There may
  be **any number of spaces** (also none) inside the markers: `${{ matrix.python }}`, `${{matrix.python}}` and
  `${{   matrix.python  }}` are the same marker.
- The path is followed **one name at a time**, to any depth. If a name is missing, or the value found so far is not a
  dict, raise **`KeyError`** (this model refuses to continue with an empty text, so that a typo cannot hide; real
  GitHub would silently use an empty string).
- Text outside the markers stays unchanged.

The function below is **wrong**. It has three bugs. Find them with the tests and fix them.

```python
import re


def lookup(path, context):
    first, _, rest = path.partition(".")
    value = context.get(first, {})
    if rest:
        value = value.get(rest, "")
    return value


def expand_expression(text, context):
    return re.sub(r"\$\{\{ (\S+) \}\}", lambda m: str(lookup(m.group(1), context)), text)
```

**Example**

```python
expand_expression("Python ${{ matrix.python }} on ${{matrix.os}}", context)   # 'Python 3.12 on ubuntu-latest'
expand_expression("ci-${{ github.ref }}", context)                            # 'ci-refs/heads/main'
expand_expression("PR ${{ github.event.pull_request.number }}", context)      # 'PR 7'
expand_expression("${{ matrix.pythn }}", context)                             # KeyError
```
