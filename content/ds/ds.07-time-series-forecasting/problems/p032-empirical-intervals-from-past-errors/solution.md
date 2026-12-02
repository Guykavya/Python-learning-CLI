## Approach

If past forecasts of horizon `k` were off by a factor in some range 80% of the time, assume the next one will be too. The horizon matters because the spread of the error grows with it; calibrating on a **different, earlier** set of origins than the ones being judged keeps the check honest.

## Code

```python
import numpy as np


def empirical_interval(bt_cal, bt_new, level=0.8):
    if not 0 < level < 1:
        raise ValueError("level must be strictly between 0 and 1")
    a = (1 - level) / 2
    err = np.log(bt_cal["actual"] / bt_cal["forecast"])
    q = err.groupby(bt_cal["horizon"]).quantile([a, 1 - a]).unstack()
    if not set(bt_new["horizon"]).issubset(set(q.index)):
        raise ValueError("bt_new has a horizon that bt_cal does not")
    lo = bt_new["forecast"].to_numpy(dtype=float) * np.exp(q.loc[bt_new["horizon"], a].to_numpy())
    hi = bt_new["forecast"].to_numpy(dtype=float) * np.exp(q.loc[bt_new["horizon"], 1 - a].to_numpy())
    return lo, hi
```

## Cost

One group-by on the calibration backtest.

## Another way

The chapter finds that on its real series the later-origin coverage falls short of the level (0.77 for an 80% interval of the direct GBM, 0.68 for the seasonal average): the signature of **drift**, errors in the later period larger than in the calibration period. On the stationary series
of this problem the coverage is close to the level, which is exactly the case the method assumes. A **quantile** model (`loss="quantile"` in gradient boosting) is the alternative that adapts the width to the features.
