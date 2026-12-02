## Walk-through

- `Scale`: `k * 2` is stored, so `get_params()["k"]` is 6, not 3: **init changes a parameter**. Nothing else is wrong.
- `Center`: `fit` has no `return self`, so `est.fit(X) is not est` (it is `None`): **fit does not return self**.
- `Level`: the learned value is stored in `mean`, which neither ends with `_` nor is a constructor argument: **learned attribute without trailing underscore: mean**.
- `Refit`: `transform` writes `mean_` (1.5 becomes 10.0), so the snapshot of the attributes differs: **transform changes learned state**.
- `Good`: all four checks pass: `ok`.

## The lesson

`Scale` breaks `clone` and every grid search (they pass the stored value back to the constructor), `Center` breaks `fit_transform` and pipelines, `Level` hides the fact that the object was fitted, `Refit` silently leaks the test data into the transformer. The last one is the one that produces wrong numbers without any error.
