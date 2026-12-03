## Approach

`tomllib.loads` gives nested dictionaries: `data["tool"]["ruff"]["lint"]["select"]`. Each table may be missing, so
walk down with `.get(key, {})` and only use the real default (`88` or `[]`) at the last step.

## Code

```python
import tomllib


def ruff_settings(text):
    data = tomllib.loads(text)
    ruff = data.get("tool", {}).get("ruff", {})
    lint = ruff.get("lint", {})
    return ruff.get("line-length", 88), lint.get("select", []), lint.get("ignore", [])
```

## Complexity

Parsing is O(n) in the size of the text; the lookups are O(1).

## Another way

A `try` / `except KeyError` around `data["tool"]["ruff"]` works too, but one missing key would then throw away the
other settings. The `.get` chain keeps each setting independent.
