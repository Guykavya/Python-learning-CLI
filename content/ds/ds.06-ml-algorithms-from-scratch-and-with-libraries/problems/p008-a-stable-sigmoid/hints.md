## Hint 1

For which sign of `z` is `exp(-z)` dangerous? For that sign, multiply the top and bottom of `1 / (1 + e^(−z))` by `e^z`: what do you get,
and is `exp(z)` safe there?

## Hint 2

```text
z = float array; out = empty like z
pos = z >= 0
out[pos]  = 1 / (1 + exp(-z[pos]))
e = exp(z[~pos]);  out[~pos] = e / (1 + e)
```
Indexing with the mask computes each formula only where it is safe.
