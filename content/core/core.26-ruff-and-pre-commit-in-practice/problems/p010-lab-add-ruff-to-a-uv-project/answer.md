**The commands**

```bash
uv init --no-package rufflab
cd rufflab
# replace main.py with the messy file
uv add --dev ruff
uv run ruff check main.py
# add [tool.ruff] and [tool.ruff.lint] to pyproject.toml
uv run ruff check main.py
uv run ruff check --fix --diff main.py
uv run ruff check --fix main.py
# fix the rest by hand
uv run ruff format main.py
uv run ruff check main.py
uv run ruff format --check main.py
```

`uv add --dev ruff` puts the line `ruff>=...` into the `dev` group of `[dependency-groups]` (not into
`dependencies`), because the program does not need Ruff to run, only the developer does. The version in the line is
the one uv installed on your day.

**The settings**

```toml
[tool.ruff]
line-length = 88

[tool.ruff.lint]
select = ["E", "F", "I", "B"]
```

**The distinct codes of step 3.** With these four families selected you should see, among others, `F401`
(unused imports `os` and `sys`), `E401` (two imports on one line) or `I001` (the import block needs sorting),
`E711` (`== None`), `B006` (mutable default argument `cache={}`), `F841` (the unused variable) and `E501` (the long
line). The exact messages and extra codes depend on the Ruff version you installed; trust your own output. With the
**default** rule set of step 2 the report is shorter and does not contain `E501` or `E711` (chapter section 3).

**After `--fix` (safe fixes).** The unused imports are removed and the imports sorted. Left for you: `E711`
(its fix is unsafe), `B006` (unsafe), `F841` (unsafe) and `E501` (no fix at all), because they might change what
the program does or need a human decision.

**A possible final `main.py`**

```python
import json


def area(r):
    if r is None:
        return 0
    return 3.14159 * r * r


def load(path, cache=None):
    if cache is None:
        cache = {}
    print("This line is much too short now, so it fits within the limit.")
    return json.dumps(path)
```

**The last line of `uv run ruff check main.py`** is `All checks passed!` (the same message as in the chapter).

**Self-check list.** You are done when all of these are true:

- [ ] `pyproject.toml` has `ruff` in `[dependency-groups]` `dev`, and a `uv.lock` exists
- [ ] Before you added the settings, the report lacked `E501` and `E711`; after, both appear
- [ ] You looked at `--diff` before applying `--fix`
- [ ] You fixed `E711`, `B006` and `F841` yourself (or read their unsafe diff first) and know what each could change
- [ ] `uv run ruff check main.py` prints `All checks passed!` and `uv run ruff format --check main.py` reports no change needed
- [ ] You ran the formatter after the fixes, not before

**Checklist: your answer should mention**
- [ ] ★ `uv add --dev ruff`, which lands in the `dev` group of `[dependency-groups]`
- [ ] ★ The settings: `line-length` under `[tool.ruff]` and `select` under `[tool.ruff.lint]`
- [ ] Which findings `--fix` repaired (unused imports, import order) and which it left (`E711`, `B006`, `F841`, `E501`)
- [ ] Read `--diff` before accepting a fix; unsafe fixes might change behaviour
- [ ] The order: `ruff check --fix` first, `ruff format` last, then both checks pass

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
