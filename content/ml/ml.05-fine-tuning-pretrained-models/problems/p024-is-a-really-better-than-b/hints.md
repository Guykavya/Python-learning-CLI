## Hint 1

Work with boolean arrays `ca = pa == y` and `cb = pb == y`. What are `ca.mean()`, `(ca & ~cb).sum()`?

## Hint 2

Why must both models use the **same** resampled indices? `ca[idx]` with `idx` of shape `(n_boot, n)` gives a `(n_boot, n)` array;
`.mean(1)` gives one accuracy per bootstrap sample.

## Hint 3

```text
idx = default_rng(seed).integers(0, n, (n_boot, n)); diffs = ca[idx].mean(1) - cb[idx].mean(1)
ci = (percentile(diffs, 2.5), percentile(diffs, 97.5))
```
