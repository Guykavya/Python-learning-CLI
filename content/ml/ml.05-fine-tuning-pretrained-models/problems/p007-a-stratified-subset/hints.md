## Hint 1

`np.where(y == c)[0]` gives the indices of class `c`. How many of them should you take for a subset of size `n`?

## Hint 2

`rng.choice(idx, k, replace=False)` picks `k` distinct elements. Make one generator, before the loop, so the result depends only on
the seed.

## Hint 3

```text
check 1 <= n <= len(y)
for c in np.unique(y): idx = where(y == c); k = min(len(idx), max(1, round(n * len(idx) / len(y)))); chosen += rng.choice(idx, k, replace=False)
return np.array(sorted(chosen))
```
