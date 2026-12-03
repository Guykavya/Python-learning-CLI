## Hint 1

Write the small question first: "does this ONE path match this ONE pattern?" It has two cases, depending on how the
pattern ends. Which string method answers the folder case, and why is "starts with" the right test, not "contains"?
Then the main function is two `any(...)` calls over the pattern lists. Which of the two conditions must be negated?

## Hint 2

```
def matches(path, pattern):
    if pattern.endswith("/"): return path.startswith(pattern)
    return fnmatchcase(path, pattern)

chosen = [p for p in files
          if any(matches(p, pat) for pat in include)
          and not any(matches(p, pat) for pat in exclude)]
return sorted(chosen)
```
