## Hint 1

The whole rule is one sentence: merging `other` into `current` fast-forwards when `current` is an ancestor of
`other`. Which set do you need to compute: the ancestors of `current`, or of `other`? Then what do you check?

## Hint 2

```
def is_fast_forward(graph, current, other):
    return current in ancestors(graph, other)       # ancestors() includes other itself
```
