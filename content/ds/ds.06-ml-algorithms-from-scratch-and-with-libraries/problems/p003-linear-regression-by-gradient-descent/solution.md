## Approach

Standardising makes the loss surface round (the chapter measured a condition number of about 1 instead of hundreds of thousands), so a
step of 0.1 is safe in every direction. The model on `z` is `b_z + Σ w_z (x − μ)/σ`; expanding it gives the weights in original units.

## Code

```python
import numpy as np


def linreg_gd(X, y, lr=0.1, epochs=10000, tol=1e-10):
    X, y = np.asarray(X, float), np.asarray(y, float)
    mu, sd = X.mean(0), X.std(0)
    sd = np.where(sd == 0, 1.0, sd)
    Z = np.column_stack([np.ones(len(X)), (X - mu) / sd])
    theta = np.zeros(Z.shape[1])
    n_epochs = 0
    for n_epochs in range(1, epochs + 1):
        grad = 2 / len(y) * Z.T @ (Z @ theta - y)
        theta -= lr * grad
        if np.max(np.abs(grad)) < tol:
            break
    w = theta[1:] / sd
    b = theta[0] - np.sum(theta[1:] * mu / sd)
    return float(b), w, n_epochs
```

## Cost

`O(n·d)` per step; a few hundred steps here.

## Another way

Stopping on "the loss changed by less than tol" looks natural but stops on flat stretches with the answer still wrong in the 5th or
6th digit; the gradient size is the honest signal (chapter section 14).
