## Hint 1

For one list of prefixes, how would you find the length of the longest one that the code starts with? What do you
return when none of them matches, and why must that number be smaller than every real length? Then: which
comparison gives "on", and what does it say for a tie?

## Hint 2

```
def longest(code, prefixes):
    best = -1
    for p in prefixes:
        if code.startswith(p) and len(p) > best: best = len(p)
    return best

return longest(code, select) > longest(code, ignore)      # strictly greater
```
