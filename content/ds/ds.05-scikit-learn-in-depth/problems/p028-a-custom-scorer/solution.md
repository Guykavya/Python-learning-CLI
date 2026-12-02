## Approach

A boolean array averages to a share. `make_scorer` wraps a function `metric(y_true, y_pred)` into a callable `scorer(estimator, X, y)` that calls `predict` for you. `greater_is_better=True` is the default; for an error metric you would pass `False` and the scorer returns the negated value (that is where `neg_mean_absolute_error` comes from).

## Code

```python
import numpy as np
from sklearn.metrics import make_scorer


def within_10pct(y_true, y_pred):
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    return float(np.mean(np.abs(y_pred - y_true) <= 0.10 * np.abs(y_true)))


def within_10pct_scorer():
    return make_scorer(within_10pct, greater_is_better=True)
```

## Cost

One pass over the rows.

## Another way

Pass the plain function to `GridSearchCV(scoring=...)` only through `make_scorer`; a bare function with the wrong signature raises an error.
