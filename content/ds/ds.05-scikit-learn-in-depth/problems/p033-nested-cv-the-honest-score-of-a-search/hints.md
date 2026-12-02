## Hint 1

What does `cross_val_score` do to the estimator you give it for every outer fold? What does that mean when the estimator is a `GridSearchCV`?

## Hint 2

```text
nested     = cross_val_score(clone(search), X, y, cv=outer).mean()
inner_best = clone(search).fit(X, y).best_score_
```
