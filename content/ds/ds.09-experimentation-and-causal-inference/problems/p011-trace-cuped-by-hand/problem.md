# Trace CUPED by hand

Chapter section 5.1. Six users have a pre-experiment spend `x` and an in-experiment spend `y`; users 1, 3 and 5 (counting from 0) are in the treatment arm. Hand-trace the program and write **every line it prints**, in order, in `answer.txt` (two decimals as printed). Useful: `np.cov(y, x)[0, 1]` is the sample covariance (divided by `n − 1`) and `np.var(x, ddof=1)` the sample variance.

```python
import numpy as np

x = np.array([2, 4, 6, 8, 10, 12], dtype=float)
y = np.array([5, 12, 12, 19, 21, 28], dtype=float)
treated = np.array([0, 1, 0, 1, 0, 1], dtype=bool)

theta = np.cov(y, x)[0, 1] / np.var(x, ddof=1)
y_adj = y - theta * (x - x.mean())
print(f"theta {theta:.2f}")
print("adjusted values:", np.round(y_adj, 2).tolist())
print(f"adjusted means: control {y_adj[~treated].mean():.2f}, treatment {y_adj[treated].mean():.2f}")
print(f"effect: raw {y[treated].mean() - y[~treated].mean():.2f}, CUPED {y_adj[treated].mean() - y_adj[~treated].mean():.2f}")
```

Useful numbers: `mean(x) = 7`, `Σ(x − 7)² = 70`, `mean(y) = 16.1667`, `Σ(x − 7)(y − 16.1667) = 149`.

## Example

For `x = [0, 2]`, `y = [1, 5]` the covariance is 4, the variance 2, `θ = 2`; the adjusted values are `1 − 2(0 − 1) = 3` and `5 − 2(2 − 1) = 3`.

## After you answer

The raw effect is 7.00 and the adjusted one 2.74. Look at the `x` values of the two arms to explain the difference.
