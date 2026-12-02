## Hint 1

After choosing some centres, compute for every point its squared distance to the **nearest** chosen centre. Why is drawing in proportion to
that distance a good way to pick a centre in an empty region?

## Hint 2

```text
r = default_rng(seed); centres = [X[r.integers(n)]]
repeat k - 1 times:
    d2 = squared distances (n, len(centres)).min(axis=1)
    centres.append(X[r.choice(n, p=d2 / d2.sum())])
```
