## Hint 1

What is the one function that scores a model on a given list of folds? What sign does `neg_mean_absolute_error` have?

## Hint 2

```text
def mae(model): -cross_val_score(model, X, y, cv=cv, scoring="neg_mean_absolute_error").mean()
out = {"base": mae(make_model())}
for s in switches: out[s] = mae(make_model(**{s: True}))
```
