## Hint 1

The tree is fitted to `y − p` and gives each row a leaf. The leaf's own value (the mean residual) is the wrong step size for the log loss.
Which sums over the leaf's rows give the Newton step of chapter section 3.3?

## Hint 2

```text
init_ = log(pbar / (1 - pbar)); F = full(n, init_)
repeat: p = sigmoid(F); g = y - p
        tree = DecisionTreeRegressor(...).fit(X, g); leaves = tree.apply(X)
        value[leaf] = g[rows].sum() / (p*(1-p))[rows].sum()
        F += lr * value[leaves]; keep (tree, value)
decision_function(X): init_ + lr * sum over stages of value[tree.apply(X)]
```
