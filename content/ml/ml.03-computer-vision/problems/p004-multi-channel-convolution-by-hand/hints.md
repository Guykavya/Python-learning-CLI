## Hint 1

How many numbers does one output value depend on? Which slice of the padded input is the window for output position `(i, j)` when the
stride is `s`? Where does the window start?

## Hint 2

Window for `(n, i, j)`: `xp[n, :, i*s : i*s + k, j*s : j*s + k]`, shape `(C_in, k, k)`, all input channels at once. Multiply it
element-wise by `weight[co]` (same shape), sum everything, add `bias[co]`. Compute `H_out` and `W_out` separately.

## Hint 3

```text
xp = F.pad(x, (padding, padding, padding, padding))
out = zeros(N, C_out, H_out, W_out, dtype=x.dtype)
for n, co, i, j:
    out[n, co, i, j] = (xp[n, :, i*s:i*s+k, j*s:j*s+k] * weight[co]).sum() + bias[co]
```
