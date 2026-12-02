## Approach

Put the intercept inside the weight vector by adding a column of ones, solve the least-squares problem, then split `θ` again.

## Code

```python
import numpy as np


def add_ones(X):
    X = np.asarray(X, dtype=float)
    return np.column_stack([np.ones(len(X)), X])


def linreg_closed(X, y):
    theta = np.linalg.lstsq(add_ones(X), np.asarray(y, dtype=float), rcond=None)[0]
    return float(theta[0]), theta[1:]
```

## Cost

About `n·d² + d³` operations: instant for a few columns, impossible for a million.

## Another way

`np.linalg.solve(Xt.T @ Xt, Xt.T @ y)` solves the normal equations directly. It squares the condition number of the problem, so with
columns of very different scales it loses digits that `lstsq` (based on an orthogonal decomposition) keeps. `inv` is worse still.
