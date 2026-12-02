# A general backtest

Chapter section 5.3. Every forecaster in this module has the same signature, `f(y_train, h, X_tr=None, X_future=None) -> array of h numbers`, so one function can backtest all of
them. `X_tr` and `X_future` carry covariates that are **known in advance** (promotions, holidays), cut at the origin like the history.

Write `backtest(y, forecaster, h=14, initial=500, step=14, window=None, X=None)`. `y` is a `pandas.Series` with a date index and `X` an optional DataFrame on the same index. For every
origin `o` in `range(initial, len(y) − h + 1, step)`:

- `y_train = y.iloc[lo:o]` with `lo = 0` (expanding window) or `max(0, o − window)` (sliding window);
- `X_tr = X.iloc[lo:o]` and `X_future = X.iloc[o:o + h]` (both `None` when `X` is `None`);
- call `forecaster(y_train, h, X_tr=X_tr, X_future=X_future)`; if it does not return exactly `h` values, raise `ValueError`;
- add `h` rows.

Return a DataFrame with the columns `origin`, `date`, `horizon`, `actual`, `forecast`: `origin` is the **date of the last training observation** (`y.index[o − 1]`), `date` the
target date, `horizon` 1 to `h`, `actual` the real value and `forecast` the forecaster's value (floats).

The tests pass **spy forecasters** that record what they were given, and check that no forecaster ever sees data from the target period.

<details><summary>The data generator the tests use (chapter section 2.1)</summary>

```python
def make_demand(start="2021-01-01", n_days=1461, seed=0):
    r = np.random.default_rng(seed)
    idx = pd.date_range(start, periods=n_days, freq="D")
    t = np.arange(n_days)
    level = 200 + 0.09 * t - 0.06 * np.maximum(t - 1100, 0)               # growth slows after day 1100
    weekly = np.array([0.85, 0.88, 0.92, 0.97, 1.12, 1.25, 1.01])         # Monday .. Sunday
    weekly = weekly / weekly.mean()
    yearly = 1 + 0.15 * np.sin(2 * np.pi * (idx.dayofyear - 100) / 365.25)
    promo = (r.random(n_days) < 0.07).astype(int)
    holiday = np.isin(idx.strftime("%m-%d"), ["01-01", "08-15", "10-02", "12-25"]).astype(int)
    noise = np.zeros(n_days)
    for i in range(1, n_days):                                             # a little autocorrelation in the noise
        noise[i] = 0.3 * noise[i - 1] + r.normal(0, 0.06)
    mean = level * weekly[idx.dayofweek] * yearly * np.where(promo == 1, 1.25, 1.0) * np.where(holiday == 1, 0.8, 1.0)
    sales = np.round(mean * np.exp(noise), 1)
    return pd.DataFrame({"sales": sales, "promo": promo, "holiday": holiday}, index=idx)
```

</details>
