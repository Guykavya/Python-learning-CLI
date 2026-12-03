## Hint 1

Walk through the spec one character at a time. Which characters may be part of a name? Stop at the
first one that is not. What is left over is the raw name; does `Django` equal `django` for pip?

## Hint 2

```
requirement_name(spec):
    start with raw = ""
    for each character ch in spec.strip():
        if ch is a letter or digit or one of "-_." : add it to raw
        else: stop the loop
    normalise: lower-case it; turn "_" and "." into "-"; make "--" into "-" until none is left
    return the result

dependency_names(text):
    data = tomllib.loads(text)
    specs = data["project"].get("dependencies", [])
    return sorted(requirement_name(s) for s in specs)
```
