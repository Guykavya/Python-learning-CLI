## Approach

Filter out the old entry with the same normalised name, append the new spec, sort by normalised name.
The filter creates a new list, so the argument is never mutated.

## Code

```python
def requirement_name(spec):
    raw = ""
    for ch in spec.strip():
        if ch.isalnum() or ch in "-_.":
            raw += ch
        else:
            break
    name = raw.lower().replace("_", "-").replace(".", "-")
    while "--" in name:
        name = name.replace("--", "-")
    return name


def add_dependency(deps, spec):
    new_name = requirement_name(spec)
    result = [old for old in deps if requirement_name(old) != new_name]
    result.append(spec)
    result.sort(key=requirement_name)
    return result
```

## Complexity

O(k log k) for `k` dependencies (the sort); the filter is O(k) calls of `requirement_name`.

## Another way

Use a dict from normalised name to spec: `table = {requirement_name(s): s for s in deps}`, then
`table[new_name] = spec`, then `[table[n] for n in sorted(table)]`. It also handles an input list that
already contains duplicates.
