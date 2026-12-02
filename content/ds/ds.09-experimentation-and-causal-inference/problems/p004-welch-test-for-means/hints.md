## Hint 1

Compute `v_c` and `v_t` (variance of each arm divided by its size, `ddof=1`) first; everything else is built from those two numbers. Why is the degrees-of-freedom formula not simply `n_c + n_t − 2`?

## Hint 2

```text
se = sqrt(v_c + v_t);  df = (v_c + v_t)^2 / (v_c^2/(n_c - 1) + v_t^2/(n_t - 1))
t = diff/se;  p = 2 * t.sf(|t|, df);  half = t.ppf(1 - alpha/2, df) * se
```
