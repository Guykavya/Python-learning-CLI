## Walk-through

Before the fit there is no `coef_`: `False`. `fit` returns `self`, so `m.fit(X, y) is m` is `True`, and now `coef_` exists: `True`. The clone has the same `alpha` (3.0) but is unfitted: `False 3.0`. Setting the clone's alpha to 0.5 does not affect `m`: `3.0 0.5`.

## The lesson

A model's parameters and its learned state are separate. Cloning keeps the first and drops the second, so each fold starts fresh and one fold's knowledge cannot leak into another.
