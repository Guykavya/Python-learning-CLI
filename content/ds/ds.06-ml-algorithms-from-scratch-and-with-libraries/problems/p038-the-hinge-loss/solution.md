## Approach

The margin `y·f(x)` is positive for a correct side and at least 1 beyond the street. The hinge turns it into a cost that is exactly 0 for the
comfortable points, which is why only the points on or inside the street (the support vectors) shape the answer.

## Code

```python
import numpy as np


def hinge(w, b, X, y):
    y = np.asarray(y, float)
    if not np.all(np.isin(y, [-1.0, 1.0])):
        raise ValueError("labels must be -1 or +1")
    return np.maximum(0.0, 1 - y * (np.asarray(X, float) @ np.asarray(w, float) + b))


def svm_objective(w, b, X, y, C):
    w = np.asarray(w, float)
    return float(0.5 * w @ w + C * hinge(w, b, X, y).sum())
```

## Cost

`O(n·d)`.

## Another way

`sklearn.metrics.hinge_loss(y, decision)` gives the **mean** hinge, without the `½‖w‖²` term. Remember which one you compare.
