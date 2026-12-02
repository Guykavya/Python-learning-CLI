## Hint 1

The denominator uses only `y_train`. How do you list the differences between each value and the value one season earlier with two slices?

## Hint 2

```text
scale = mean(|y[m:] - y[:-m]|)       (error if len(y) <= m or scale == 0)
MASE = mean(|y_true - y_pred|) / scale
```
