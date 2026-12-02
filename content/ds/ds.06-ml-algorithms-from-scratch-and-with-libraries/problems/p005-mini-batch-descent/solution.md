## Approach

Each group gives a noisy estimate of the full gradient. Dividing by the group size keeps every step on the same scale, including the small
last group. The decaying step size lets the noise die down so the answer settles near the optimum.

## Code

```python
import numpy as np


def linreg_minibatch(X, y, lr=0.05, epochs=50, batch=32, seed=0):
    r = np.random.default_rng(seed)
    X, y = np.asarray(X, float), np.asarray(y, float)
    Xt = np.column_stack([np.ones(len(X)), X])
    theta = np.zeros(Xt.shape[1])
    for epoch in range(epochs):
        order = r.permutation(len(y))
        step = lr / (1 + 0.1 * epoch)
        for start in range(0, len(y), batch):
            idx = order[start:start + batch]
            grad = 2 / len(idx) * Xt[idx].T @ (Xt[idx] @ theta - y[idx])
            theta -= step * grad
    return theta
```

## Cost

The same `O(n·d)` per epoch as batch descent, but `n / batch` steps per epoch instead of one.

## Another way

`SGDRegressor` in scikit-learn is the library version (one row per step, its own learning-rate schedules). Its result is also only
approximately the least-squares answer; that is the "approximate" row of the chapter's table in section 1.2.
