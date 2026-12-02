## Hint 1

`y[-m:]` is the last 7 values: `[17, 21, 29, 24, 13, 16, 19]`. The seasonal naive forecast for the next 3 days is its first three values.

## Hint 2

Drift: `slope = (19 − 10) / 9 = 1.0`, so the forecasts are `19 + 1, 19 + 2, 19 + 3`. MAE of drift: errors `|18 − 20|, |22 − 21|, |30 − 22|` = 2, 1, 8: mean 11/3.
