# Sort the imports

Ruff's `I` rules (isort) put the imports of a file into **groups** and sort each group (chapter section 3). Write a
small version, `sort_imports(lines, stdlib, third_party)`.

`lines` is a list of import lines, each one of two shapes: `import x` or `from x import y` (one module per `import`,
no parentheses, no `as`). `stdlib` and `third_party` are sets of **top-level module names**.

The module of `import a.b` or `from a.b import c` is `a.b`; its **top-level name** is the part before the first dot
(`a`). For `from . import x` or `from .pkg import y` the top-level name is empty.

Rules:

1. **Groups**, in this order: standard library (top-level name in `stdlib`), third party (in `third_party`), local
   (everything else, including relative imports).
2. Groups are separated by **one empty string** `""` in the returned list. An empty group adds nothing, and there is
   no `""` at the start or at the end.
3. **Inside a group**: first all the `import x` lines, then all the `from x import y` lines (this is the default
   of isort). Each of these two blocks is sorted by the module name, **ignoring case**. Lines with the same module
   keep their original order (the sort is stable).
4. **Exact duplicate lines** are removed; the first copy stays.
5. Blank or whitespace-only input lines are ignored. Any other kind of line raises `ValueError`.
6. Do not change the list you were given.

**Example**

```python
sort_imports(
    ["import sys", "from mylib import tool", "import requests", "import os", "from json import dumps"],
    stdlib={"os", "sys", "json"},
    third_party={"requests"},
)
# ["import os", "import sys", "from json import dumps",
#  "",
#  "import requests",
#  "",
#  "from mylib import tool"]
```
