## Hint 1

Before you add anything, ask: what does the text have to look like for a bump to make sense? Which tool tells you
that "all of the text is three groups of digits separated by dots"? And once you have the three numbers as `int`,
which of them stay, which one grows and which ones become zero for each `part`?

## Hint 2

```
match = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", version)
if not match: raise ValueError(f"cannot bump {version!r}: ... ")
major, minor, patch = ints of the three groups
if part == "major": return f"{major + 1}.0.0"
if part == "minor": return f"{major}.{minor + 1}.0"
if part == "patch": return f"{major}.{minor}.{patch + 1}"
raise ValueError(unknown part)
```
