## Hint 1

For `parse_scripts`: what does `tomllib.loads` give for a text that has `[project.scripts]`? It is a dict inside a
dict inside a dict. What should `.get` return when a level is missing? For `resolve`: which string method cuts a text
at the **first** colon and tells you whether there was a colon at all? And which method answers "is this text a valid
Python name?" for each piece?

## Hint 2

```
parse_scripts:
    return dict(tomllib.loads(text).get("project", {}).get("scripts", {}))

resolve:
    module, colon, attr = spec.partition(":")
    parts = module.split(".")
    if not colon or not all(p.isidentifier() for p in parts) or not attr.isidentifier():
        raise ValueError(f"not a valid entry point: {spec!r}")
    return module, attr
```
