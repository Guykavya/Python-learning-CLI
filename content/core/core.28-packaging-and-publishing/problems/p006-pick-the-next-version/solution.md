## Approach

Validate first (the shape of `current`, the words of `changes`). Then find the **biggest** change with three `in`
tests in order of size, turn it into a level (`major`, `minor` or `patch`) using the 0.x convention, and apply a small
bump helper that adds 1 to that level and resets the lower ones.

## Code

```python
import re

CHANGES = {"breaking", "feature", "fix"}


def next_version(current, changes):
    match = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", current)
    if not match:
        raise ValueError(f"not a plain MAJOR.MINOR.PATCH release: {current!r}")
    unknown = [c for c in changes if c not in CHANGES]
    if unknown:
        raise ValueError(f"unknown change {unknown[0]!r}: use breaking, feature or fix")
    if not changes:
        return current
    major, minor, patch = (int(n) for n in match.groups())
    if "breaking" in changes:
        level = "minor" if major == 0 else "major"
    elif "feature" in changes:
        level = "minor" if major >= 1 else "patch"
    else:
        level = "patch"
    if level == "major":
        return f"{major + 1}.0.0"
    if level == "minor":
        return f"{major}.{minor + 1}.0"
    return f"{major}.{minor}.{patch + 1}"
```

## Complexity

O(c) for `c` changes.

## Another way

Give every change a rank (`fix` 0, `feature` 1, `breaking` 2) and take `max(...)`. That removes the chain of `in`
tests, and it is the natural step when a fourth kind of change appears. Real tools read the kinds from commit
messages (Conventional Commits: `fix:`, `feat:`, `feat!:`) and apply the same rule.
