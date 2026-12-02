# AR(1) from scratch

Chapter section 8.2. An **AR(1)** model says today depends linearly on yesterday: `y_t = c + φ·y_{t−1} + ε_t`. Its long-run mean is `μ = c / (1 − φ)` (for `|φ| < 1`), and the best forecast decays from the last
value towards that mean: step `k` is `μ + φ^k (y_last − μ)`.

Write:

1. `fit_ar1(y)`: estimate `(c, phi)` by **least squares**: regress `y[1:]` on a column of ones and `y[:-1]` (`np.linalg.lstsq`). Return two floats.
2. `forecast_ar1(c, phi, last, h)`: the array of the `h` forecasts for steps `1 … h`. Raise `ValueError` if `|phi| >= 1` (no long-run mean: the series is not stationary).

The tests simulate `y_t = 3 + 0.7 y_{t−1} + ε_t` (so the mean is 10) and require `phi` within 0.05 of 0.7 (measured while writing this problem: 0.672 on 1,000 values).

## Example

```text
fit_ar1 on a long series from y_t = 3 + 0.7 y_{t−1} + noise   ->   about (3.26, 0.67)
forecast_ar1(c=2, phi=0.5, last=10, h=3)   ->   mean 4;  [7.0, 5.5, 4.75]
```
