## Hint 1

What does `tomllib.loads` return for `[tool.ruff.lint]`? Think of dictionaries inside dictionaries. Which dictionary
method gives a default instead of raising `KeyError` when a key is missing? What must the default be at each level
so that the next lookup still works?

## Hint 2

```
data = tomllib.loads(text)
ruff = data.get("tool", {}).get("ruff", {})
lint = ruff.get("lint", {})
return ruff.get("line-length", 88), lint.get("select", []), lint.get("ignore", [])
```
