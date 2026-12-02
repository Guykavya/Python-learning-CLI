# The verdict

Chapter section 5.6. A forecast is only claimed to be an improvement when the evidence supports it. The language has **three** outcomes, not two:

| interval of the skill vs the baseline | verdict |
|---|---|
| the whole interval is above 0 (`lo > 0`) | `"beats"` |
| the whole interval is below 0 (`hi < 0`) | `"worse"` |
| it contains 0 | `"no better"` ("not distinguishable from"): keep the simpler forecaster |

Write `verdict(name, bt_model, bt_base)` returning one of the three strings. Include your `skill_ci` of p016 (paste it into the file) and use its default settings (`n_boot=4000`, `seed=0`).
If the two backtests have different origins, raise `ValueError` with the model `name` in the message.

Note what the rule does **not** do: a positive point estimate whose interval contains 0 is `"no better"`.

## Example

```text
a model with half the baseline's error at every origin  ->  "beats"
a model with 1.5 times the error                        ->  "worse"
skill +0.04 with interval [-0.05, +0.13]                ->  "no better"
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
