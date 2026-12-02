# Spot the contract violation

Chapter section 6. Four tiny transformers each break **one** rule of the estimator contract; a fifth obeys all of them. Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run the code before you write your answer.

```python
import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin


class Scale(TransformerMixin, BaseEstimator):
    def __init__(self, k=1):
        self.k = k * 2
    def fit(self, X, y=None):
        self.mean_ = float(np.mean(X))
        return self
    def transform(self, X):
        return np.asarray(X) - self.mean_


class Center(TransformerMixin, BaseEstimator):
    def __init__(self, k=1):
        self.k = k
    def fit(self, X, y=None):
        self.mean_ = float(np.mean(X))
    def transform(self, X):
        return np.asarray(X) - self.mean_


class Level(TransformerMixin, BaseEstimator):
    def __init__(self, k=1):
        self.k = k
    def fit(self, X, y=None):
        self.mean = float(np.mean(X))
        return self
    def transform(self, X):
        return np.asarray(X) - self.mean


class Refit(TransformerMixin, BaseEstimator):
    def __init__(self, k=1):
        self.k = k
    def fit(self, X, y=None):
        self.mean_ = float(np.mean(X))
        return self
    def transform(self, X):
        self.mean_ = float(np.mean(X))
        return np.asarray(X) - self.mean_


class Good(TransformerMixin, BaseEstimator):
    def __init__(self, k=1):
        self.k = k
    def fit(self, X, y=None):
        self.mean_ = float(np.mean(X))
        return self
    def transform(self, X):
        return np.asarray(X) - self.mean_


def audit(cls):
    problems = []
    est = cls(k=3)
    if est.get_params()["k"] != 3:
        problems.append("init changes a parameter")
    X = np.array([[1.0], [2.0]])
    if est.fit(X) is not est:
        problems.append("fit does not return self")
    learned = [a for a in vars(est) if not a.endswith("_") and a not in est.get_params()]
    if learned:
        problems.append("learned attribute without trailing underscore: " + ",".join(learned))
    before = repr(sorted(vars(est).items()))
    est.transform(np.array([[10.0]]))
    if repr(sorted(vars(est).items())) != before:
        problems.append("transform changes learned state")
    return problems or ["ok"]


for cls in (Scale, Center, Level, Refit, Good):
    print(cls.__name__ + ":", "; ".join(audit(cls)))
```

Reminder: `get_params()` reads the attribute with the **name of each constructor argument**. In `audit`, `learned` lists instance attributes that do not end with `_` and are not constructor arguments.

## Example

If a class `Zero` had `fit` that sets `self.n = 5` and returns `self`, `audit(Zero)` would give `["learned attribute without trailing underscore: n"]`, and the program would print `Zero: learned attribute without trailing underscore: n`.

## After you answer

- Which of the four breaks would `clone` or a grid search expose first, and which would only show up as a wrong number?
