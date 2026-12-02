## Hint 1

You need the z-statistic after **every** look, not only the last: a running (cumulative) sum, divided by the square root of the number of observations so far. Which NumPy method gives running sums along an axis?

## Hint 2

```text
d = normal(size=(sims, K)) * sqrt(per_look)                    one batch sum per look
z = d.cumsum(axis=1) / sqrt(per_look * [1..K])
return mean( any over looks of |z| > crit )
```
