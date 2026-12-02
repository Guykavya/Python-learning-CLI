## Approach

Support vectors are the points whose hinge loss is not "safely zero": on the street's edge (margin exactly 1, up to the solver's precision)
or inside it. The tolerance absorbs the solver's rounding.

## Code

```python
import numpy as np


def support_vectors(w, b, X, y, tol=1e-3):
    yy = np.where(np.asarray(y) > 0, 1.0, -1.0)
    margins = yy * (np.asarray(X, float) @ np.asarray(w, float) + b)
    return np.flatnonzero(margins <= 1 + tol)


def margin_width(w):
    return float(2 / np.linalg.norm(w))
```

## Cost

`O(n·d)`.

## Another way

In the dual, the support vectors are the points with a non-zero multiplier `α_i` (`SVC.dual_coef_`): that is how `SVC.support_` is defined.
The chapter's dataset had 45 of 200 points on or inside the margin; a smaller `C` widens the street and makes more support vectors.
