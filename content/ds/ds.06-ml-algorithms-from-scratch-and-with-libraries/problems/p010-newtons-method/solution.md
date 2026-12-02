## Approach

The objective is convex and smooth, so Newton's method converges from 0 in a handful of steps. The matrix `reg` (identity with a 0 for the
intercept) adds the penalty's gradient `w` and curvature `1` only to the weights.

## Code

```python
import numpy as np
from scipy import special


def logreg_newton(X, y, C=1.0, max_steps=25, tol=1e-10):
    X, y = np.asarray(X, float), np.asarray(y, float)
    Xt = np.column_stack([np.ones(len(X)), X])
    theta = np.zeros(Xt.shape[1])
    reg = np.eye(Xt.shape[1])
    reg[0, 0] = 0.0
    steps = 0
    for _ in range(max_steps):
        p = special.expit(Xt @ theta)
        grad = C * Xt.T @ (p - y) + reg @ theta
        if np.max(np.abs(grad)) < tol:
            break
        H = C * (Xt.T * (p * (1 - p))) @ Xt + reg
        theta = theta - np.linalg.solve(H, grad)
        steps += 1
    return theta, steps
```

## Cost

Each step costs `O(n·d²)` to build `H` plus `O(d³)` to solve: fine up to a few thousand columns. scikit-learn's `newton-cholesky` solver
is this algorithm; the default `lbfgs` builds a cheap approximation of `H` instead.

## Another way

Gradient descent with step `1/(C·n)` (chapter section 3.2) reaches the same answer in hundreds of steps instead of 6-8.
