# MASE

Chapter section 4.2. MAE depends on the units of the series, so it cannot be compared across products. The **mean absolute scaled error** divides the MAE by the error of
a simple benchmark measured on the **training history only**:

```text
scale = mean( |y_train[m:] − y_train[:−m]| )          (the in-sample MAE of the seasonal naive forecast)
MASE  = MAE(y_true, y_pred) / scale
```

Write `mase(y_true, y_pred, y_train, m=7)`. Raise `ValueError` if `len(y_train) <= m` or if the scale is 0 (a constant seasonal series: the ratio is undefined).
Values below 1 mean "better than the seasonal naive forecast was on the training data".

## Example

```text
y_train = [10, 12, 14, 11, 13, 15]    m = 3      differences y[3:] − y[:3] = [1, 1, 1]  ->  scale 1
mase([12, 14], [11, 15], y_train, m=3)  ->  MAE 1.0 / 1.0 = 1.0
```
