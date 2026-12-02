## Approach

Learned numbers go on attributes with a trailing underscore; constructor arguments are stored as they are. The mixins supply `score`
(R²) and `get_params`/`set_params`, which `clone` and `cross_val_score` use to build a fresh copy per fold.

## Code

```python
import numpy as np
from sklearn.base import BaseEstimator, RegressorMixin


class LinearRegressionGD(RegressorMixin, BaseEstimator):
    def __init__(self, learning_rate=0.1, max_iter=100000, tol=1e-10):
        self.learning_rate = learning_rate
        self.max_iter = max_iter
        self.tol = tol

    def fit(self, X, y):
        X, y = np.asarray(X, float), np.asarray(y, float)
        mu, sd = X.mean(0), X.std(0)
        sd = np.where(sd == 0, 1.0, sd)
        Z = np.column_stack([np.ones(len(X)), (X - mu) / sd])
        theta = np.zeros(Z.shape[1])
        for self.n_iter_ in range(1, self.max_iter + 1):
            grad = 2 / len(y) * Z.T @ (Z @ theta - y)
            theta -= self.learning_rate * grad
            if np.max(np.abs(grad)) < self.tol:
                break
        self.coef_ = theta[1:] / sd
        self.intercept_ = float(theta[0] - np.sum(theta[1:] * mu / sd))
        return self

    def predict(self, X):
        return np.asarray(X, float) @ self.coef_ + self.intercept_
```

## Cost

`O(n·d)` per iteration, a few hundred iterations.

## Another way

Put a `StandardScaler` in front with a pipeline and descend on raw `Z` without back-conversion; then `coef_` is in standardised units, so
it no longer matches `LinearRegression.coef_` (the pipeline's predictions still would). The class converts back so the weights mean
"per unit of the original column".
