## Approach

On centred data the best intercept is 0, so the weights can be solved without one; the penalty then touches only `w`. The intercept is
recovered from the means.

## Code

```python
import numpy as np


def ridge_closed(X, y, alpha):
    X, y = np.asarray(X, float), np.asarray(y, float)
    xm, ym = X.mean(0), y.mean()
    Xc, yc = X - xm, y - ym
    w = np.linalg.solve(Xc.T @ Xc + alpha * np.eye(X.shape[1]), Xc.T @ yc)
    return float(ym - xm @ w), w
```

## Cost

`O(n·d² + d³)`, like ordinary least squares. The `+ αI` also makes the system solvable when columns are collinear.

## Another way

Keep the ones column and put `α` on every diagonal entry except the intercept's (`reg = α·I; reg[0, 0] = 0`). It gives the same answer.
The chapter shows what goes wrong otherwise: with `α = 1000` the penalised intercept falls to 0.055 instead of 3.188.
