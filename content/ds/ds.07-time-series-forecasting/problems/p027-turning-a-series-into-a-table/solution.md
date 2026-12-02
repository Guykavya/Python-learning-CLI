## Approach

A lag is a shifted copy of the series; a "rolling feature of the past" is a shifted series that is then rolled. Both make row `t` depend only on rows before `t`. Dropping the incomplete rows at the start is the price of having history.

## Code

```python
import pandas as pd


def lag_table(y, lags, rolls):
    if any(j < 1 for j in lags):
        raise ValueError("every lag must be at least 1")
    X = pd.DataFrame({f"lag{j}": y.shift(j) for j in lags})
    for w in rolls:
        X[f"roll{w}"] = y.shift(1).rolling(w).mean()
    X = X.dropna()
    return X, y.loc[X.index]
```

## Cost

`O(n · number of features)`.

## Another way

For a multi-step forecast (`h > 1`) a lag is usable only if it is **old enough**: to predict `h` days ahead, `y[t − 1]` of the target day lies in the future of the origin. Section 9.3 solves it with a direct table whose features are all measured at the origin.
