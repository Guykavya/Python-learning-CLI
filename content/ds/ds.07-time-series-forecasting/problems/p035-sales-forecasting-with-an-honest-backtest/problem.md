# Sales forecasting with an honest backtest

Chapter section 12 (the module project, `forecast_lab`). This problem is the module's `build` assessment. A retailer asks one question: **"Is your model better than just repeating last week?"** Build the harness that answers it honestly and **refuses to claim a win the data
do not support**.

Write one function, `forecast_study(y, X=None, model=None, h=14, initial=500, step=14)`, in `solution.py`. `y` is a daily sales `Series` with a date index, `X` an optional DataFrame of **known-in-advance** covariates (for example `promo` and `holiday`) on the same index, and
`model` an optional forecaster `f(y_train, h, X_tr=None, X_future=None) -> array of h numbers`. If `model` is `None`, use **your own default model** (a real model: Holt-Winters on the log scale as in p024 is a good choice; keep one fit under about 2 seconds).
Everything the function needs, you write in the file (the pieces are your solutions of p007, p013, p016 and p017).

**What it does**

1. Forecasters, all with the standard signature: `"mean"`, `"naive"`, `"seasonal naive"` (season 7), `"drift"`, `"seasonal average"` (4 weeks) and `"model"`.
2. A rolling-origin backtest (expanding window, a new forecast at every origin) with origins `range(initial, len(y) − h + 1, step)`, **identical for all six**. The training data and the covariates `X_tr` end at the origin, `X_future` holds only the `h` target days.
3. The scale of MASE comes from the first `initial` days only: `mean(|y[7:initial] − y[:initial − 7]|)`.
4. The skill of the `model` against `"seasonal naive"` with a 95% interval from the origin bootstrap of p016 (`n_boot=4000`, `seed=0`), and the same against the **best baseline** (the baseline with the lowest MAE).
5. Verdicts as in p017: `"beats"` (`lo > 0`), `"worse"` (`hi < 0`), otherwise `"no better"`.

**What it returns**: a dict with the keys

| key | value |
|---|---|
| `"protocol"` | `{"h": h, "initial": initial, "step": step, "origins": number of origins}` |
| `"backtests"` | `{name: backtest DataFrame}` for the six names above (columns `origin, date, horizon, actual, forecast`; `origin` = date of the last training value) |
| `"summary"` | DataFrame indexed by name (the six names, in the order above) with the columns `MAE`, `MASE`, `bias` (forecast − actual), `skill` (`1 − MAE / MAE of seasonal naive`) |
| `"ci"` | `(point, lo, hi)` of the `model` against `"seasonal naive"` |
| `"verdict"` | the word for `"ci"` |
| `"best_baseline"` | the name of the baseline with the lowest MAE |
| `"ci_best"`, `"verdict_best"` | the same against the best baseline |

The tests check: the origins, that **no forecaster ever sees data after its origin** (a spy model; and a **corruption test**: replace the data after day 600 with garbage and forecasts made earlier must not change), the MASE scale, that the verdicts agree with their intervals, that the
result is reproducible, and a second store of another length. Start the `solution.py` from your solutions of the earlier problems.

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


## What to hand in besides the tests (chapter section 12.7)

The report for two series, a paragraph per model (where it wins and loses), a recommendation in plain words (a "no better" verdict means *use the simple one*), and one deliberately leaky forecaster of your own with the corruption test failing for it.
