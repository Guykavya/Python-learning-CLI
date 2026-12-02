## Hint 1

`cost_complexity_pruning_path` returns an object with `ccp_alphas` (and `impurities`). Each alpha is a point where the optimal pruned tree
changes. Why is the last one useless as a model?

## Hint 2

```text
alphas = DecisionTreeClassifier(random_state=0).cost_complexity_pruning_path(X, y).ccp_alphas[:-1]
scores = [mean(cross_val_score(DecisionTreeClassifier(ccp_alpha=a, random_state=0), X, y, cv=cv)) for a in alphas]
best = largest a among those with the top score
```
