# Forecast errors

Chapter section 4.2. An error is `e = actual − forecast`. Write the five numbers the chapter uses to summarise errors. All take two array-likes of the same length
(`y_true`, `y_pred`) and return a Python `float`.

| function | formula |
|---|---|
| `mae` | mean of `|e|` |
| `rmse` | square root of the mean of `e²` |
| `mape` | mean of `|e| / |actual|`; **raise `ValueError`** if any actual value is 0 |
| `smape` | mean of `2|e| / (|actual| + |forecast|)`; a term where both are 0 counts as 0 |
| `bias` | mean of `forecast − actual` (positive = too high on average) |

Raise `ValueError` if the two arrays have different lengths.

## Example

```text
actual   = [100, 200, 300]       forecast = [110, 180, 330]
MAE 20.0    RMSE 21.602    MAPE 0.1    sMAPE 0.0986    bias +6.667
```
