## Hint 1

First decide **which one** change counts: with a list of words, how can you ask "is there any `breaking`?" before
"is there any `feature`?" without sorting? Then ask a second question that only depends on the current version: is
`MAJOR` zero? Which of the three bump levels does each answer give?

## Hint 2

```
validate current with re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", current)  -> ValueError if no match
validate every change is in {"breaking", "feature", "fix"}           -> ValueError otherwise
if not changes: return current
if "breaking" in changes:  level = "minor" if major == 0 else "major"
elif "feature" in changes: level = "minor" if major >= 1 else "patch"
else (only fixes):         level = "patch"
return bump(current, level)      # a small helper: add 1 to the level, reset the lower ones
```
