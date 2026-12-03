## Approach

Reduce each list to one number: the length of the longest prefix of `code` in it, or `-1` if no prefix matches.
Then the rule is on only when the select number is strictly bigger. The `-1` makes "nothing matched" lose to any
real match, and `-1 > -1` is false, so a code that nobody selected is off.

## Code

```python
def longest(code, prefixes):
    best = -1
    for prefix in prefixes:
        if code.startswith(prefix) and len(prefix) > best:
            best = len(prefix)
    return best


def is_selected(code, select, ignore):
    return longest(code, select) > longest(code, ignore)
```

## Complexity

O((s + i) * p) for `s` select and `i` ignore entries of prefix length at most `p`; in practice tiny.

## Another way

Sort every entry by length and walk from the longest to the shortest, stopping at the first one that matches the
code: if it came from `select` the rule is on, otherwise off. It gives the same answer.
