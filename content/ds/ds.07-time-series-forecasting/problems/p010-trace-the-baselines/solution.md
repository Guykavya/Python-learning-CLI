## Walk-through

- naive: `[19, 19, 19]`; errors 1, 3, 11, MAE 5.000.
- seasonal naive: last week was `[17, 21, 29, 24, 13, 16, 19]`; steps 1-3 repeat `[17, 21, 29]`; errors 1, 1, 1, MAE 1.000.
- drift: slope 1; `[20, 21, 22]`; errors 2, 1, 8, MAE 3.667.

## The lesson

The series has a strong weekly pattern (weekend peak 29-30), so the forecaster that repeats the pattern wins and the two that ignore it (naive, drift) lose.
Which baseline wins is information about the series: here, seasonality matters more than trend.
