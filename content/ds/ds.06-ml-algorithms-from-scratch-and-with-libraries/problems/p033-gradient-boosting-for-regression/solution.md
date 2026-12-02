## Approach

Each tree fixes part of what the ensemble so far gets wrong. The learning rate shrinks every correction so that many small trees share the
work, which generalises better than a few big steps.

## Code

```python
import numpy as np
from sklearn.tree import DecisionTreeRegressor


class BoostScratch:
    def __init__(self, n_estimators=100, learning_rate=0.1, max_depth=3, min_samples_leaf=1):
        self.n_estimators = n_estimators
        self.learning_rate = learning_rate
        self.max_depth = max_depth
        self.min_samples_leaf = min_samples_leaf

    def fit(self, X, y):
        y = np.asarray(y, float)
        self.init_ = float(y.mean())
        F = np.full(len(y), self.init_)
        self.trees_ = []
        for _ in range(self.n_estimators):
            tree = DecisionTreeRegressor(max_depth=self.max_depth, min_samples_leaf=self.min_samples_leaf,
                                         random_state=0).fit(X, y - F)
            F += self.learning_rate * tree.predict(X)
            self.trees_.append(tree)
        return self

    def staged_predict(self, X):
        F = np.full(len(X), self.init_)
        for tree in self.trees_:
            F = F + self.learning_rate * tree.predict(X)
            yield F

    def predict(self, X):
        F = np.full(len(X), self.init_)
        for tree in self.trees_:
            F += self.learning_rate * tree.predict(X)
        return F
```

## Cost

`n_estimators` tree fits on all rows; prediction walks every tree.

## Another way

scikit-learn's boosting trees used to be fitted with the `friedman_mse` criterion. In scikit-learn 1.9 that name is deprecated because it
always chose the same splits as `squared_error` (the chapter's note in section 8.2 shows why), so the plain regression tree reproduces it.
