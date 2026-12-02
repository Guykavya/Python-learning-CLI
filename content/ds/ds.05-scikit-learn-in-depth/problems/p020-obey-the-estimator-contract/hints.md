## Hint 1

Go through the four rules one by one. For each rule, which line of your class makes it true? The starter breaks at least two of them.

## Hint 2

```text
fit:       X = validate_data(self, X, dtype="numeric"); low_ = quantile(...); high_ = quantile(...); return self
transform: check_is_fitted(self); X = validate_data(self, X, dtype="numeric", reset=False); return clip(X, low_, high_)
names:     _check_feature_names_in(self, input_features)
```
