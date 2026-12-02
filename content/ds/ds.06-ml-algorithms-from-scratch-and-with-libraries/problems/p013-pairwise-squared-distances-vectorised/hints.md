## Hint 1

Expand `(a − b)·(a − b)`. Which of the three terms depends on both rows, and which matrix product computes it for all pairs at once?

## Hint 2

```text
aa = (A**2).sum(1)[:, None]     # shape (nA, 1)
bb = (B**2).sum(1)[None, :]     # shape (1, nB)
d2 = aa - 2 * A @ B.T + bb      # shape (nA, nB) by broadcasting
return maximum(d2, 0)
```
