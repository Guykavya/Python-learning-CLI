## Approach

`pd.date_range(start, periods=h, freq="D")` knows the calendar. The start is the last training date plus one day, so the result never overlaps the history.

## Code

```python
import pandas as pd


def future_index(y_train, h):
    return pd.date_range(y_train.index[-1] + pd.Timedelta(days=1), periods=h, freq="D")
```

## Cost

`O(h)`.

## Another way

`y_train.index[-1] + pd.to_timedelta(np.arange(1, h + 1), unit="D")` gives the same dates. For a series with another frequency use
`y_train.index.freq` instead of `"D"`.
