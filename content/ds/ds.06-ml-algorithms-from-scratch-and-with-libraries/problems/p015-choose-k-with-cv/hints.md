## Hint 1

`cross_val_score(pipeline, X, y, cv=cv)` returns one accuracy per fold. Why must the scaler be part of the pipeline you give it instead of
scaling `X` once beforehand?

## Hint 2

```text
scores = {k: mean(cross_val_score(make_pipeline(StandardScaler(), KNeighborsClassifier(k)), X, y, cv=cv)) for k in ks}
top = max(scores.values())
best = min(k for k in ks if scores[k] == top)
```
