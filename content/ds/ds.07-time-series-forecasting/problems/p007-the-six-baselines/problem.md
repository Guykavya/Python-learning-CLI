# The six baselines

Chapter section 4.1. Before any model, forecast with the simplest rules. Every forecaster in this module has the same shape:
`f(y_train, h, X_tr=None, X_future=None, ...) -> numpy array of h numbers`. `y_train` is a `pandas.Series` (daily, in time order). The two covariate arguments are
accepted and **ignored** by these baselines, so they can be used in a backtest. The season is `m = 7` days.

Write these six functions:

| function | forecast for step `k = 1 … h` |
|---|---|
| `f_mean(y_train, h)` | the mean of the whole history |
| `f_naive(y_train, h)` | the last observed value |
| `f_snaive(y_train, h, m=7)` | the value one season ago: step `k` repeats `y_train[-m + (k−1) % m]` |
| `f_drift(y_train, h)` | last value + `k ·` slope, slope `= (last − first) / (n − 1)` |
| `f_savg(y_train, h, m=7, weeks=4)` | mean of the same position in the last `weeks` seasons (reshape the last `weeks · m` values to `(weeks, m)` and average the rows) |
| `f_snaive_drift(y_train, h, m=7)` | `f_snaive` + `c ·` (number of seasons ahead), `c` = mean of `y[m:] − y[:-m]`, seasons ahead of step `k` = `(k−1) // m + 1` |

## Example

```text
y_train = [10, 12, 14, 13, 20, 30, 16,  12, 14, 15, 17, 24, 36, 18]       (two weeks)
f_snaive(y_train, 3)          ->  [12, 14, 15]
f_savg(y_train, 3, weeks=2)   ->  [11, 13, 14.5]      ((10+12)/2, (12+14)/2, (14+15)/2)
f_snaive_drift(y_train, 3)    ->  [15, 17, 18]        c = 3
```
