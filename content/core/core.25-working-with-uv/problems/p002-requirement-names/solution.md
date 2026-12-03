## Approach

The name is the longest prefix made of name characters (`str.isalnum()` plus `-`, `_`, `.`). Then
normalise: lower case, and collapse each run of separator characters into one `-`. For the second
function, parse the TOML, read the list (default `[]`) and sort the normalised names.

## Code

```python
import tomllib

NAME_CHARS = "-_."


def requirement_name(spec):
    raw = ""
    for ch in spec.strip():
        if ch.isalnum() or ch in NAME_CHARS:
            raw += ch
        else:
            break
    name = raw.lower().replace("_", "-").replace(".", "-")
    while "--" in name:
        name = name.replace("--", "-")
    return name


def dependency_names(text):
    specs = tomllib.loads(text)["project"].get("dependencies", [])
    return sorted(requirement_name(spec) for spec in specs)
```

## Complexity

`requirement_name` is O(n) in the length of the spec. `dependency_names` is O(k log k) for `k`
dependencies (the sort), plus parsing.

## Another way

The standard rule is a regular expression: `re.sub(r"[-_.]+", "-", name).lower()`. The packaging
library has `packaging.utils.canonicalize_name` which does exactly this, and
`packaging.requirements.Requirement(spec).name` parses the whole spec. Writing the loop yourself
shows what those do.
