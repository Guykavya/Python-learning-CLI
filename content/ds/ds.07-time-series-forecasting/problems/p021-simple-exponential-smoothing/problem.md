# Simple exponential smoothing

Chapter section 7.1. **Simple exponential smoothing (SES)** keeps one number, the **level** `l`, and updates it with each observation:

```text
l_t = α · y_t + (1 − α) · l_{t−1}         the forecast for every future step is the last level
```

Write two functions:

1. `ses_fit(y, alpha, level0)` returns `(one_step, level)`: `one_step[t]` is the forecast of `y[t]` made **before** seeing it (so `one_step[0] = level0`), and `level` is the level after the last observation.
   Raise `ValueError` if `alpha` is not between 0 and 1 (inclusive).
2. `ses_forecast(level, h)` returns `h` copies of the level.

The tests compare with `statsmodels` `SimpleExpSmoothing(y, initialization_method="known", initial_level=level0).fit(smoothing_level=alpha, optimized=False)` (`fittedvalues` and `forecast`), and check the two special
cases of the chapter: `α = 1` is the naive forecast, `α = 0` never moves.

## Example

```text
y = [10, 12], alpha = 0.5, level0 = 10
one_step = [10, 10],   after y0: l = 10;   after y1: l = 0.5·12 + 0.5·10 = 11   ->  level = 11
```
