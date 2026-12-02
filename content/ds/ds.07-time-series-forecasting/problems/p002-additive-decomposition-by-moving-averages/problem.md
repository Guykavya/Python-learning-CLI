# Additive decomposition by moving averages

Chapter section 2.3. Classical decomposition splits a series into **trend + seasonal + remainder**. Write `decompose(y, m)` for a series `y`
(array or Series) with a season of length `m`, returning three float arrays `(trend, seasonal, remainder)` of the same length as `y`.

1. **Trend**: a centred moving average.
   - `m` odd: the mean of the `m` values centred on `t`.
   - `m` even: the `2 × m` average: a window of `m + 1` values centred on `t`, in which the two end values count **half** (weights
     `[0.5, 1, 1, ..., 1, 0.5] / m`).
   - Positions without a full window (the first and last values) are `NaN`.
2. **Seasonal**: `detrended = y − trend`. For each position `i = 0 … m−1` take the mean of `detrended[i], detrended[i+m], detrended[i+2m], …`
   (ignoring `NaN`), subtract the mean of those `m` numbers so that they add up to 0, and repeat them along the series (`seasonal[t] = pattern[t % m]`).
3. **Remainder**: `y − trend − seasonal` (`NaN` where the trend is `NaN`).

The tests compare with `statsmodels.tsa.seasonal.seasonal_decompose(y, model="additive", period=m)` for `m = 7`, `4` and `12`.

## Example

```text
y = [1, 2, 3, 1, 2, 3, 1, 2, 3], m = 3
trend     = [nan, 2, 2, 2, 2, 2, 2, 2, nan]
seasonal  = [-1, 0, 1, -1, 0, 1, -1, 0, 1]
remainder = [nan, 0, 0, 0, 0, 0, 0, 0, nan]
```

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
