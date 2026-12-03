## Approach

Three fixes in one loop: use `data.get(section, {})` so a missing section is harmless; visit both section names;
and look at the **type** of each value (`str` for the short form, a `dict` for the table form).

## Code

```python
import tomllib


def read_deps(text):
    data = tomllib.loads(text)
    deps = {}
    for section in ("dependencies", "dev-dependencies"):
        for name, spec in data.get(section, {}).items():
            if isinstance(spec, str):
                deps[name] = spec
            else:
                deps[name] = spec.get("version", "*")
    return deps
```

## Complexity

O(n) in the size of the file.

## Another way

Real Cargo has more shapes: `serde.workspace = true`, `[target.'cfg(unix)'.dependencies]`,
`[build-dependencies]` and renamed packages. A complete reader would collect all of them. For a tool that only
needs the common cases, the loop above is enough; the lesson is to **look at the shape** of the data before you
index into it.
