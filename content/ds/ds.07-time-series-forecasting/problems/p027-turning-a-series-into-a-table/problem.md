# Turning a series into a table

Chapter sections 9.1 and 6.2. Machine-learning models want rows of features and a target. For forecasting you build that table from the series, and **every column must be computable before the day it
predicts**.

Write `lag_table(y, lags, rolls)`. `y` is a `pandas.Series` (daily, in time order). Return `(X, target)`:

- one column `lag{j}` for each `j` in `lags` (in the given order): `y.shift(j)`, the value `j` days earlier. Every `j` must be at least 1; otherwise raise `ValueError` (lag 0 is the target itself);
- then one column `roll{w}` for each `w` in `rolls`: the **mean of the `w` values before today**, `y.shift(1).rolling(w).mean()`;
- keep only the rows in which **every** feature is defined (drop the rows that contain `NaN`);
- `target` is `y` on the same rows (a Series with the same index as `X`).

The tests run the truncation test of p018 and the "change today's value" check of p019 on your table, and check its shape.

## Example

```text
y = [5, 7, 6, 9, 8, 10],  lags = [1, 2],  rolls = [3]
X:   lag1 lag2 roll3                   target
3:     6    7   6.0     (5+7+6)/3        9
4:     9    6   7.33                     8
5:     8    9   7.67                     10
```
