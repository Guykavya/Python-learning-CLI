# Empirical intervals from past errors

Chapter section 10.3. A model-free way to put an interval around **any** point forecaster: collect the **relative errors** `log(actual / forecast)` from earlier backtest origins **by horizon**, and use their quantiles to scale a new point forecast
(the idea behind conformal prediction).

Write `empirical_interval(bt_cal, bt_new, level=0.8)` returning `(lo, hi)`, two NumPy arrays aligned with the rows of `bt_new`. Both arguments are backtest DataFrames (`origin, date, horizon, actual, forecast`, problem p013). Let `a = (1 − level) / 2`.

1. From `bt_cal`: `err = log(actual / forecast)`; for each horizon the quantiles `a` and `1 − a` of `err` (the default linear interpolation of `pandas`/`numpy`).
2. For each row of `bt_new`: `lo = forecast · exp(quantile_a of its horizon)` and `hi = forecast · exp(quantile_{1−a} of its horizon)`.

Raise `ValueError` if `level` is not strictly between 0 and 1, or if `bt_new` has a horizon that `bt_cal` does not.

The tests calibrate on the **earlier** half of the origins of a seasonal-naive backtest (3,000 stationary days, 207 origins) and measure the coverage on the **later** half for levels 0.8 and 0.9: within 0.05 of the level for three seeds
(measured while writing this problem: deviations up to 0.034).

## Example

```text
calibration at horizon 1: forecast 100, actuals 90, 100, 110, 120, 80;  level 0.6
-> quantiles of log(actual/100) at 0.2 and 0.8 -> lo, hi = 50 · exp(q) for a new forecast of 50
```
