## Hint 1

How can you cut a string into "the letters at the start" and "the digits at the end"? A regular expression with two
groups does it in one step, and a failed match gives you a signal for the malformed codes. What do `re.fullmatch` and
`match.groups()` return?

## Hint 2

```
FAMILIES = {"E": "pycodestyle-error", ... , "UP": "pyupgrade"}
m = re.fullmatch(r"([A-Z]+)([0-9]+)", code)
if m is None: raise ValueError(...)
prefix, number = m.groups()
return FAMILIES.get(prefix, "unknown"), prefix, number
```
