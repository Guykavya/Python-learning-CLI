# Trend and seasonality strength

Chapter section 2.4. Two numbers summarise a decomposition: the **strength** of a component `C` (the trend or the seasonal part) against the remainder `R`:

```text
strength(C, R) = max(0, 1 − Var(R) / Var(C + R))
```

It is near 1 when the component explains almost all the variation, and near 0 when the remainder dominates.

Write two functions:

1. `strength(component, remainder)`: the formula above for two equal-length arrays (variance with `ddof=0`). If `Var(C + R) = 0`, return `0.0`.
2. `seasonal_strength(y, m)`: decompose `y` with `statsmodels.tsa.seasonal.seasonal_decompose(y, model="additive", period=m)`, keep the positions where the remainder is
   not `NaN`, and return `strength(seasonal, remainder)` on them.

The tests apply it to `log(sales)` of the chapter's data (the weekly season is strong, measured about 0.76) and to white noise (measured about 0.006).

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
