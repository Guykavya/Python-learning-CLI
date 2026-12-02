## Hint 1

What shape does `x.mean(0)` have for a `(2, 2)` tensor, and what shape does `x.mean(0, keepdim=True)` have? Which of the two can be
subtracted from `x` so that every **column** gets its own mean?

## Hint 2

For the distances: if `a` becomes shape `(n, 1, d)` and `b` becomes `(1, m, d)`, what shape does `a - b` have? Then reduce over the
last dimension.

## Hint 3

```text
mean = x.mean(dim, keepdim=True)
std  = sqrt(((x - mean) ** 2).mean(dim, keepdim=True))
return (x - mean) / std

diff = a[:, None, :] - b[None, :, :]      # (n, m, d)
return (diff ** 2).sum(-1)
```
