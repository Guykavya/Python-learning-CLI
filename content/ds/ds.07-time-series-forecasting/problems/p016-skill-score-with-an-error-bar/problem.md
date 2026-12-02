# Skill score with an error bar

Chapter section 5.6. A model beats a baseline if its **skill** `1 − MAE_model / MAE_baseline` is positive **and the positive value is not luck**. Measure the luck with a **paired bootstrap that resamples whole origins** (the unit of independence, because forecasts inside one origin share the same history).

Write `skill_ci(bt_model, bt_base, n_boot=4000, seed=0)`; both arguments are backtest DataFrames (`origin, date, horizon, actual, forecast`, problem p013). Return `(point, lo, hi)`:

1. For each backtest, the **mean absolute error per origin** (`groupby("origin")`). Raise `ValueError` if the two backtests do not have identical origins.
2. `point = 1 − mean(model errors) / mean(baseline errors)` (means over origins).
3. Bootstrap: `rng = np.random.default_rng(seed)`; draw `n_boot` samples of origin positions with replacement (`rng.integers(0, n_origins, (n_boot, n_origins))`), and in each sample compute
   the skill from the resampled **pair** of per-origin errors (the same positions for both models).
4. `lo, hi` = the 2.5th and 97.5th percentiles of the bootstrap skills.

Return plain floats. Comparing a backtest with itself must give `(0.0, 0.0, 0.0)`.

## Example

```text
a model whose error is exactly half the baseline's at every origin  ->  (0.5, 0.5, 0.5)    (no variation to resample)
a model with a noisy ratio                                          ->  (0.18, 0.06, 0.29)  for example
```

<details><summary>A helper the tests use to build backtests with chosen errors</summary>

```python
def make_bt(errors, h=14, start="2023-01-01", noise=None):
    """A backtest frame with one row per (origin, step). Every row of origin i has |error| = errors[i] (times `noise` rows, if given)."""
    rows = []
    for i, e in enumerate(errors):
        origin = pd.Timestamp(start) + pd.Timedelta(days=14 * i)
        for k in range(h):
            f = 1.0 if noise is None else noise[i][k]
            rows.append((origin, origin + pd.Timedelta(days=k + 1), k + 1, 100.0, 100.0 + e * f))
    return pd.DataFrame(rows, columns=["origin", "date", "horizon", "actual", "forecast"])
```

</details>
