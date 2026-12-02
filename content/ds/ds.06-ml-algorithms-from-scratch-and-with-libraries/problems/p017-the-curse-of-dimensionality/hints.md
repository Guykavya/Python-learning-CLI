## Hint 1

Why must `P[0]` be excluded from its own distance list? What would `min` be, and what would happen to `(max − min) / min`?

## Hint 2

```text
P = default_rng(seed).random((n, d))
dist = sqrt(((P[1:] - P[0])**2).sum(1))
return (dist.max() - dist.min()) / dist.min()
```
