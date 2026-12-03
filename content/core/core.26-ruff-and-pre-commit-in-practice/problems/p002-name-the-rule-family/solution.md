## Approach

A rule code is `[A-Z]+` followed by `[0-9]+` and nothing else. `re.fullmatch` checks the whole string at once, and
its two groups are the prefix and the number. A dictionary maps known prefixes to names; `.get(prefix, "unknown")`
handles the rest.

## Code

```python
import re

FAMILIES = {
    "E": "pycodestyle-error",
    "W": "pycodestyle-warning",
    "F": "pyflakes",
    "I": "isort",
    "B": "bugbear",
    "UP": "pyupgrade",
}


def rule_family(code):
    match = re.fullmatch(r"([A-Z]+)([0-9]+)", code)
    if match is None:
        raise ValueError(f"not a rule code: {code!r}")
    prefix, number = match.groups()
    return FAMILIES.get(prefix, "unknown"), prefix, number
```

## Complexity

O(len(code)) for the match, O(1) for the lookup.

## Another way

Loop over the characters with `str.isalpha()` and `str.isdigit()` and cut where the letters stop. It works, but it needs extra checks
for `E5x1` or `501E`; the regex expresses the whole shape in one line.
