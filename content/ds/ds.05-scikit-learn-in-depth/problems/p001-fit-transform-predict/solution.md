## Approach

`fit` learns from the training rows (it stores learned attributes ending in `_`), `predict` applies what was learned. The test rows are never given to `fit`.

## Code

```python
def fit_and_predict(model, X_train, y_train, X_test):
    model.fit(X_train, y_train)
    return model.predict(X_test)
```

## Cost

One fit, one predict.

## Another way

`model.fit(X_train, y_train).predict(X_test)` works because `fit` returns `self`.
