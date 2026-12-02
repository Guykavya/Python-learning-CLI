## Hint 1

Which function builds a run of consecutive dates? What must its first date be, and how do you move one day forward from the last date?

## Hint 2

```text
start = y_train.index[-1] + one day
return pd.date_range(start, periods=h, freq="D")
```
