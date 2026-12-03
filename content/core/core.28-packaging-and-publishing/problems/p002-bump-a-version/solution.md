## Approach

Check the shape of the text with one `fullmatch`, take the three numbers as integers, and build the new text for the
level. The shape check is what rejects pre-, post- and dev releases: they are not three plain numbers.

## Code

```python
import re


def bump(version, part):
    match = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", version)
    if not match:
        raise ValueError(f"cannot bump {version!r}: it is not a plain MAJOR.MINOR.PATCH release")
    major, minor, patch = (int(n) for n in match.groups())
    if part == "major":
        return f"{major + 1}.0.0"
    if part == "minor":
        return f"{major}.{minor + 1}.0"
    if part == "patch":
        return f"{major}.{minor}.{patch + 1}"
    raise ValueError(f"unknown part {part!r}: use major, minor or patch")
```

## Complexity

O(n) for the match, O(1) for the arithmetic.

## Another way

`uv version --bump minor` does the same on `pyproject.toml` (chapter section 2.3), and it also understands
pre-releases (`--bump beta`). With the `packaging` library you would parse the version into a `Version` object and
read `.release`; here a regular expression keeps the rule visible.
