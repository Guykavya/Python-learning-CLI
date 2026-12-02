## Hint 1

The algorithm is the one of problem p003. What belongs in `__init__`, what in `fit`, and which attributes end with `_`?

## Hint 2

```text
class LinearRegressionGD(RegressorMixin, BaseEstimator):
    __init__: store learning_rate, max_iter, tol
    fit: standardise, loop with self.n_iter_ as counter, stop on max|grad| < tol,
         self.coef_ = theta[1:]/sd; self.intercept_ = theta[0] - sum(theta[1:]*mu/sd); return self
    predict: X @ coef_ + intercept_
```
