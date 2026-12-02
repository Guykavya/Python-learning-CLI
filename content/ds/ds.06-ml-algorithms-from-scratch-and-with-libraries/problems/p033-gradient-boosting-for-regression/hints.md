## Hint 1

The residual `y − F` is the negative gradient of `½(y − F)²` with respect to `F`. During `fit`, `F` is updated after each tree; during
`predict`, which numbers do you need to rebuild `F` for new rows?

## Hint 2

```text
fit: init_ = mean(y); F = full(n, init_)
     repeat: tree = DecisionTreeRegressor(max_depth, min_samples_leaf, random_state=0).fit(X, y - F)
             F += lr * tree.predict(X); keep tree
predict: init_ + lr * sum(tree.predict(X) for tree in trees)
staged_predict: F = init_; for tree: F = F + lr*tree.predict(X); yield F
```
