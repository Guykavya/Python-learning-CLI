## Approach

Three bugs, three fixes in one line:

1. **Case**: the result was not lower-cased. Add `.lower()`.
2. **The dot**: the character class was `[-_]`, so `ruamel.yaml` stayed as it was. Put the dot in the class: `[-_.]`.
3. **Runs**: the pattern matched one character at a time, so `foo--bar` became `foo--bar` (each `-` replaced by `-`). Add `+` so that a whole run of separators becomes **one** hyphen.

## Code

```python
import re


def normalize_name(name):
    return re.sub(r"[-_.]+", "-", name).lower()
```

## Complexity

O(n) in the length of the name.

## Another way

Without a regular expression: loop over the characters, and write a hyphen only when the previous written character
was not one. The one-line regular expression is the definition used by PEP 503 itself.
