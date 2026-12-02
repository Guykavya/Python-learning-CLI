# Backtest Holt-Winters

Chapter section 7.4. Write the forecaster of the chapter, `f_hw(y_train, h, X_tr=None, X_future=None)`, returning `h` numbers **on the original scale**:

- take the logarithm of `y_train` (the series is multiplicative: log makes it additive);
- fit `statsmodels.tsa.holtwinters.ExponentialSmoothing(np.log(y_train), trend="add", damped_trend=True, seasonal="add", seasonal_periods=7, initialization_method="estimated").fit()`;
- return `np.exp(fit.forecast(h))` as a NumPy array.

The tests run your forecaster in a rolling-origin backtest (h = 14, first 500 days, then every 28 days: 8 refits, about 1 s) on the chapter's demand data for three seeds, and require it to beat the
**naive** and **seasonal naive** forecasts. (Measured while writing this problem, MAE: Holt-Winters 21.2 / 20.9 / 17.4 against seasonal naive 27.5 / 25.0 / 25.3.)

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
