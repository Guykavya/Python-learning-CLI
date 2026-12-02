## Hint 1

Two parts. First the safety check on `x` (is it balanced between the arms?), then the adjustment. For `θ`, use all users together, **not** one arm at a time.

## Hint 2

```text
smd = (mean_t - mean_c) / sqrt((var_t + var_c)/2);  z = smd / sqrt(1/n_t + 1/n_c);  if |z| > max_z: raise ValueError("... pre-treatment ...")
theta = cov(y, x)[0, 1] / var(x, ddof=1);  return y - theta * (x - x.mean())
```
