# Future index for a horizon

Chapter section 1.2 and 4.1. A forecast is a set of numbers **for future dates**, so every forecaster first needs the dates it is forecasting for.

Write `future_index(y_train, h)`. `y_train` is a `pandas.Series` with a daily `DatetimeIndex`. Return a `DatetimeIndex` with the **`h` days that
follow the last training date**, one per day, in order. The last training date itself is not part of the result. `h = 0` gives an empty index.

Do not compute dates by adding 30 to the day number: months have different lengths and years can be leap years. Let pandas count.

## Example

```text
y_train ends on 2023-12-30, h = 4   ->   2023-12-31, 2024-01-01, 2024-01-02, 2024-01-03
y_train ends on 2024-02-28, h = 3   ->   2024-02-29, 2024-03-01, 2024-03-02       (2024 is a leap year)
```
