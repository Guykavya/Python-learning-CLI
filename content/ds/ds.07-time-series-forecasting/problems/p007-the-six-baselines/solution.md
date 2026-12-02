## Approach

Six rules that need no fitting. Each is a different belief: nothing changes (mean), the last value persists (naive), the weekly pattern repeats (seasonal naive), the
trend continues (drift), the pattern repeats but smoothed over several weeks (seasonal average), the pattern repeats and shifts by the typical week-to-week change
(seasonal naive + drift).

## Code

```python
import numpy as np


def f_mean(y_train, h, X_tr=None, X_future=None):
    return np.full(h, float(np.mean(y_train)))


def f_naive(y_train, h, X_tr=None, X_future=None):
    return np.full(h, float(np.asarray(y_train)[-1]))


def f_snaive(y_train, h, X_tr=None, X_future=None, m=7):
    last = np.asarray(y_train, dtype=float)[-m:]
    return np.array([last[k % m] for k in range(h)])


def f_drift(y_train, h, X_tr=None, X_future=None):
    y = np.asarray(y_train, dtype=float)
    slope = (y[-1] - y[0]) / (len(y) - 1)
    return y[-1] + slope * np.arange(1, h + 1)


def f_savg(y_train, h, X_tr=None, X_future=None, m=7, weeks=4):
    y = np.asarray(y_train, dtype=float)
    profile = y[-m * weeks:].reshape(weeks, m).mean(axis=0)
    return np.array([profile[k % m] for k in range(h)])


def f_snaive_drift(y_train, h, X_tr=None, X_future=None, m=7):
    y = np.asarray(y_train, dtype=float)
    change = np.mean(y[m:] - y[:-m])
    steps = np.arange(1, h + 1)
    return f_snaive(y_train, h, m=m) + change * ((steps - 1) // m + 1)
```

## Cost

`O(n + h)`.

## Another way

In the chapter's last-28-days test, plain seasonal naive (44.9 MAE) was **worse** than the overall mean (33.4) because it copies last week's promotion spikes, and the
seasonal average (31.1) won. Always try the whole family before claiming a win.
