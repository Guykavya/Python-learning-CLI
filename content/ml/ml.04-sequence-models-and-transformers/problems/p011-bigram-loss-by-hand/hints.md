## Hint 1

List the pairs of `"abab"`: `(a, b)`, `(b, a)`, `(a, b)`. Which characters are followed by something, and how often? (The final `b` is
not.) The rows print the counts for next = `a` then next = `b`.

## Hint 2

With `k = 1` and `V = 2`: `p(b|a) = (2 + 1) / (2 + 2)` and `p(a|b) = (1 + 1) / (1 + 2)`. The train loss averages three `-ln p` values;
the held-out text `"baa"` has two pairs, and one of them never occurred in training.

## Hint 3

```text
train, k=1: (-ln 3/4 - ln 2/3 - ln 3/4) / 3        held-out, k=1: (-ln 2/3 - ln p(a|a)) / 2 with p(a|a) = (0 + 1) / (2 + 2)
k=0: every training pair has p = 1; the unseen pair has p = 0
```
