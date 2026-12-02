## Hint 1

For which values of `z` does `np.exp(-z)` overflow? And `np.exp(z)`? Can you use a different (but equal) formula on each half so
that `exp` only ever sees numbers `≤ 0`?

## Hint 2

`e^z / (1 + e^z)` equals `1 / (1 + e^(−z))` (multiply top and bottom by `e^(−z)`). Use a boolean mask `pos = z >= 0` and fill the two
halves of a float output array separately. For the ReLU family, `np.where(z > 0, ..., ...)` gives both the function and the
derivative.

## Hint 3

```text
z = float array of the input
out = empty float array like z
pos = z >= 0
out[pos]  = 1 / (1 + exp(-z[pos]))
out[~pos] = exp(z[~pos]) / (1 + exp(z[~pos]))
d_sigmoid: s = sigmoid(z); return s * (1 - s)
d_relu: 1.0 where z > 0 else 0.0;  d_leaky_relu: 1.0 where z > 0 else alpha
```
