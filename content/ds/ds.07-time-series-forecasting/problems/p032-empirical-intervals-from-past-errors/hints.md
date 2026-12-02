## Hint 1

Work on the log scale: `log(actual / forecast)` is a relative error, so the same quantiles can be applied to a forecast of 50 or of 500. Which pandas call gives two quantiles of a group at once, and how do you look them up by each row's horizon?

## Hint 2

```text
a = (1 - level) / 2
err = log(actual / forecast) of bt_cal;   q = err.groupby(horizon).quantile([a, 1 - a]).unstack()      # rows: horizon, columns: a and 1-a
lo = forecast * exp(q.loc[bt_new.horizon, a]);  hi = forecast * exp(q.loc[bt_new.horizon, 1 - a])
```
