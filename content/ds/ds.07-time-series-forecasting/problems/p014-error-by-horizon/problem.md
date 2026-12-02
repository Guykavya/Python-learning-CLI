# Error by horizon

Chapter section 5.5. Forecasts get worse further out, and a model that wins at one step may lose at fourteen. A backtest summarised by one number hides that.

A backtest result is a DataFrame with the columns `origin, date, horizon, actual, forecast` (problem p013). Write `by_horizon(results, names)`:

- `results` is a dict `{model name: backtest DataFrame}`;
- `names` is a list of the model names to include (in that order);
- return a DataFrame whose **index is the horizon** (1, 2, …, sorted) and whose **columns are the names**; every cell is the mean absolute error of that model at that horizon.

Raise `ValueError` if a name is not in `results`.

## Example

```text
two origins, h = 2; actual 10 everywhere; naive forecasts 9 and 12 (step 1), 8 and 13 (step 2):
       naive
1        1.5          (|10−9| and |10−12| average to 1.5)
2        2.5
```
