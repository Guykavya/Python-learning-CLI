## Approach

`np.unique(y, return_inverse=True)` gives both the sorted classes and a 0/1 coding, so any two labels work. The shapes `(1, d)` and `(1,)` are
what scikit-learn's binary `LogisticRegression` uses, so code written for one works with the other.

## Code

```python
import numpy as np
from scipy import special
from sklearn.base import BaseEstimator, ClassifierMixin

class LogisticRegressionNewton(ClassifierMixin, BaseEstimator):
    """Binary logistic regression: 0.5*|w|^2 + C*sum(log loss), intercept not penalised, Newton's method."""

    def __init__(self, C=1.0, max_iter=50, tol=1e-10):
        self.C = C
        self.max_iter = max_iter
        self.tol = tol

    def fit(self, X, y):
        X = np.asarray(X, float)
        self.classes_, yb = np.unique(y, return_inverse=True)
        if len(self.classes_) != 2:
            raise ValueError("LogisticRegressionNewton needs exactly two classes")
        Xt = np.column_stack([np.ones(len(X)), X])
        theta = np.zeros(Xt.shape[1])
        reg = np.eye(Xt.shape[1])
        reg[0, 0] = 0.0
        self.n_iter_ = 0
        for _ in range(self.max_iter):
            p = special.expit(Xt @ theta)
            grad = self.C * Xt.T @ (p - yb) + reg @ theta
            if np.max(np.abs(grad)) < self.tol:
                break
            H = self.C * (Xt.T * (p * (1 - p))) @ Xt + reg
            theta = theta - np.linalg.solve(H, grad)
            self.n_iter_ += 1
        self.intercept_ = np.array([theta[0]])
        self.coef_ = theta[None, 1:]
        return self

    def decision_function(self, X):
        return np.asarray(X, float) @ self.coef_[0] + self.intercept_[0]

    def predict_proba(self, X):
        p = special.expit(self.decision_function(X))
        return np.column_stack([1 - p, p])

    def predict(self, X):
        return self.classes_[(self.decision_function(X) > 0).astype(int)]
```

## Cost

A handful of Newton steps, each `O(n·d² + d³)`.

## Another way

`LogisticRegression(solver="newton-cholesky")` is scikit-learn's own version of this solver; it also handles several classes, sample weights
and sparse inputs.
