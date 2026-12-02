## Hint 1

An epoch is one pass over all rows in a new random order. How many steps does an epoch of 70 rows with batch 32 have, and how big is the last one?

## Hint 2

```text
r = default_rng(seed); Xt = [ones, X]; theta = zeros
for epoch in range(epochs):
    order = r.permutation(n); step = lr / (1 + 0.1*epoch)
    for start in range(0, n, batch):
        idx = order[start:start+batch]
        theta -= step * 2/len(idx) * Xt[idx].T @ (Xt[idx] @ theta - y[idx])
```
