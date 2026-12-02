## Hint 1

Convert to boolean arrays. Which boolean expression is true exactly for "A right and B wrong"?

## Hint 2

`(ca & ~cb).sum()` counts `b`. Check your result: `diff` must equal `ca.mean() - cb.mean()`.

## Hint 3

```text
ca, cb = asarray(correct_a, bool), asarray(correct_b, bool); check lengths
b = int((ca & ~cb).sum()); c = int((~ca & cb).sum()); return b, c, (b - c) / len(ca)
```
