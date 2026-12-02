# Fix the leaky feature table

Chapter sections 6.1 to 6.3. A colleague builds the feature table for a **one-day-ahead** forecast of daily sales: row `t` holds the features used to predict `s[t]`, so every feature
must be computable **before day `t` is over**, from `s[0] … s[t−1]` only. Their `starter.py` runs and gives a lovely holdout error, because four of its six columns look into the future.

Fix `make_features(s)` (a daily `pandas.Series` in, a DataFrame out) without renaming or removing any column. The six columns must mean:

| column | meaning (all computed from `s[t−1]` and earlier) |
|---|---|
| `lag1` | yesterday's sales |
| `lag7` | the sales of the same weekday last week |
| `roll7` | the mean of the **7 days before** today |
| `smooth` | the mean of the **5 days before** today |
| `growth` | yesterday's relative change: `s[t−1] / s[t−2] − 1` |
| `z` | yesterday's sales standardised with the mean and standard deviation of `lag1` **over the rows up to today only** (expanding statistics) |

The tests (a) run the truncation test of p018 on your function **and** a second check that changes the value `s[t]` itself and requires row `t` to stay the same (the truncation test cannot see a feature that uses today's value), (b) check that each column has the meaning above (correlation with the honest definition above 0.9 after the first 60 rows),
(c) fit a gradient-boosting model on the first 800 days and require the **holdout MAE** on the rest to be **honest**: at least 25% worse than with the leaky features and within 15% of the honest reference
(measured while writing this problem: leaky 17.9, honest 25.8, seasonal naive 26.0 on seed 0).

The starter also returns the leaky `s.pct_change().shift(-1)` as `growth`: a growth rate that is not known yet.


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
