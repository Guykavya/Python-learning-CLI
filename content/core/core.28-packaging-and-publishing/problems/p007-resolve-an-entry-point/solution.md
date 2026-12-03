## Approach

Both functions are about the shape of text. `parse_scripts` walks into the dict that `tomllib` returns, with `.get`
and an empty dict as the default at each level. `resolve` splits at the first colon with `partition`, then checks that
every piece is a valid identifier.

## Code

```python
import tomllib


def parse_scripts(text):
    return dict(tomllib.loads(text).get("project", {}).get("scripts", {}))


def resolve(spec):
    module, colon, attr = spec.partition(":")
    parts = module.split(".")
    if not colon or not all(p.isidentifier() for p in parts) or not attr.isidentifier():
        raise ValueError(f"not a valid entry point: {spec!r}")
    return module, attr
```

## Complexity

O(n) in the size of the text.

## Another way

A regular expression does the same check in one line: `^[A-Za-z_]\w*(\.[A-Za-z_]\w*)*:[A-Za-z_]\w*$` (it accepts only
ASCII names; `isidentifier` also accepts other letters, as Python does). The real launcher then calls
`importlib.import_module(module)` and `getattr(...)`, as chapter section 4.3 shows with `json:dumps`.
