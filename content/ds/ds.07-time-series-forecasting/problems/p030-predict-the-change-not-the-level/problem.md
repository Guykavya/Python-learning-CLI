# Predict the change, not the level

Chapter sections 9.3 and 9.6. A tree cannot **extrapolate**: asked about a level higher than any it has seen, it answers with the highest level it has seen. On a growing series a model that predicts the **raw level** therefore
under-forecasts. The cure is to predict the target **relative to the current level** (the same idea as differencing in ARIMA).

Write the forecaster `f_gbm_relative(y_train, h, X_tr=None, X_future=None)` returning `h` numbers on the original scale. Work in logs, `ly = np.log(y_train)`, `n = len(ly)`:

1. **Level at time `t`**: `lvl[t]` = the mean of `ly[t − 27 : t + 1]` (the last 28 days, including `t`).
2. **Training table**: for every origin `t` from 35 to `n − 2` and every step `k = 1 … h` with `t + k ≤ n − 1`: let `T = t + k` and `J = ceil(k / 7)`. Features, in this order:
   `ly[T − 7J] − lvl[t]` (same weekday, most recent week already known at `t`), `ly[T − 7(J + 1)] − lvl[t]` (one week earlier), `k`, and the weekday of date `T` (0 = Monday, from the series' date index).
   Target: `ly[T] − lvl[t]`.
3. Fit `HistGradientBoostingRegressor(max_iter=100, learning_rate=0.1, max_depth=3, random_state=0)`.
4. **Forecast** from the last origin `t = n − 1`: the same four features for each `k = 1 … h` (all are known at `n − 1`), prediction `p`, forecast `exp(lvl[n − 1] + p)`.

The tests run a backtest on a series with an exponential trend (4 origins, h = 14) for three seeds and require your MAE to be **below 85% of the raw-level version's** (the same model without subtracting the level; measured ratios 0.69, 0.57, 0.68), and check that
nothing depends on the unit: multiplying the whole series by 10 multiplies the forecast by 10.

<details><summary>The test series</summary>

```python
def trending(seed, n=420):
    """A weekly pattern on an exponentially growing level, with multiplicative noise."""
    r = np.random.default_rng(seed)
    idx = pd.date_range("2022-01-03", periods=n)
    w = np.array([0.85, 0.88, 0.92, 0.97, 1.12, 1.25, 1.01])
    w = w / w.mean()
    return pd.Series(100 * np.exp(0.004 * np.arange(n)) * w[idx.dayofweek] * np.exp(r.normal(0, 0.05, n)), index=idx)
```

</details>
