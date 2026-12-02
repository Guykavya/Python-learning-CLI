## Hint 1

Put the two checks in one private method that both `predict` and `predict_proba` call first (for example `_jll`). What does
`check_is_fitted(self, "theta_")` look for?

## Hint 2

```text
fit: ... ; self.n_features_in_ = X.shape[1]
_jll(X): check_is_fitted(self, "theta_"); X = float array
         if X.shape[1] != n_features_in_: raise ValueError(f"X has {X.shape[1]} features, but ... {n_features_in_}")
         return log prior - 0.5*sum(log(2 pi var)) - 0.5*sum((x - theta)^2 / var)
```
