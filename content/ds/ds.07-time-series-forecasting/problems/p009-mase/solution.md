## Approach

The denominator is "how wrong would seasonal naive have been on the history", a measure of how hard the series is. Dividing by it makes errors comparable between a
series of units sold and a series of thousands of euros.

## Code

```python
import numpy as np


def mase(y_true, y_pred, y_train, m=7):
    y = np.asarray(y_train, dtype=float)
    if len(y) <= m:
        raise ValueError("y_train must be longer than the season")
    scale = np.mean(np.abs(y[m:] - y[:-m]))
    if scale == 0:
        raise ValueError("the in-sample seasonal-naive error is 0: MASE is undefined")
    mae = np.mean(np.abs(np.asarray(y_true, dtype=float) - np.asarray(y_pred, dtype=float)))
    return float(mae / scale)
```

## Cost

`O(n)`.

## Another way

For a non-seasonal series use `m = 1` (the naive forecast's in-sample error). MASE must never use the test data in its denominator: the chapter's backtest computes the
scale from the first 1,000 days only, for every origin.
