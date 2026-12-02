## Hint 1

Centre the series first: `d = y − mean(y)`. For lag `k`, which slice of `d` is `y_t` and which is `y_{t−k}`? How many products are there?

## Hint 2

```text
d = y - y.mean(); denom = sum(d**2)
acf[k] = sum(d[k:] * d[:n-k]) / denom        (for k = 0 this is sum(d*d)/denom = 1)
```
