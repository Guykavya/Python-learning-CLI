## Hint 1

The algorithm is p010's. The new parts are the contract: what goes in `__init__`, which attributes end with `_`, what shapes scikit-learn
uses for `coef_` and `intercept_`, and how labels like `"churn"`/`"stay"` become 0/1.

## Hint 2

```text
classes_, yb = unique(y, return_inverse=True); if len(classes_) != 2: raise ValueError
Newton loop as in p010 with yb, counting self.n_iter_
intercept_ = array([theta[0]]); coef_ = theta[None, 1:]
predict = classes_[(decision_function(X) > 0).astype(int)]
```
