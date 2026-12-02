## Hint 1

You have written every piece already: the six forecasters (p007, p024), `backtest` (p013), `skill_ci` (p016) and the verdict rule (p017). The new work is assembling them so that **the same origins** and the **same protocol** apply to all six, and returning the report in the shape of the table. Start with the backtest of the baselines only, check the numbers by hand on one origin, then add the model.

## Hint 2

```text
forecasters = {mean, naive, seasonal naive, drift, seasonal average, "model": model or your default}
backtests   = {name: backtest(y, fn, h, initial, step, X)}            # training data end at the origin
scale       = mean(|y[7:initial] - y[:initial-7]|)                    # only the first `initial` days
summary     = one row per name: MAE, MASE = MAE/scale, bias = mean(forecast - actual), skill = 1 - MAE/MAE(seasonal naive)
best        = baseline with the lowest MAE
ci, ci_best = skill_ci(model vs seasonal naive), skill_ci(model vs best);  verdict words from lo and hi
```
