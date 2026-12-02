## Hint 1

What does `cross_val_score` return? What do you do with its sign? How can the same `cv` list be given to every model?

## Hint 2

```text
cols = {name: -cross_val_score(model, X, y, cv=cv, scoring="neg_mean_absolute_error") for name, model in models.items()}
return pd.DataFrame(cols)
```
