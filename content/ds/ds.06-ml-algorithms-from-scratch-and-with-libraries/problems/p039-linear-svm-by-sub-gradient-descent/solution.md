## Approach

A sub-gradient step always moves towards lower objective on average, but near the optimum the set of violators flips back and forth, so the
raw iterates oscillate. With steps shrinking like `1/t` and an average over the second half, the oscillations cancel and the average
converges to the optimum ("approximate" row of the chapter's table in section 1.2).

## Code

```python
import numpy as np


def linear_svm_subgradient(X, y, C=1.0, iters=20000):
    X = np.asarray(X, float)
    y = np.where(np.asarray(y) > 0, 1.0, -1.0)
    w, b = np.zeros(X.shape[1]), 0.0
    w_avg, b_avg, count = np.zeros_like(w), 0.0, 0
    for t in range(1, iters + 1):
        viol = y * (X @ w + b) < 1
        gw = w - C * (y[viol, None] * X[viol]).sum(0)
        gb = -C * y[viol].sum()
        step = 1.0 / (t + 100)
        w, b = w - step * gw, b - step * gb * 0.5
        if t > iters // 2:
            count += 1
            w_avg += (w - w_avg) / count
            b_avg += (b - b_avg) / count
    return w_avg, b_avg
```

## Cost

`O(iters · n · d)`: about a second for 20,000 steps on 200 points.

## Another way

`SVC` solves the **dual** problem with SMO (libsvm) and converges exactly; `SGDClassifier(loss="hinge")` is the library's stochastic
sub-gradient solver for very large data.
