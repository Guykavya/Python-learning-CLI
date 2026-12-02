# Grid search over alpha and a preprocessing choice

Chapter section 9. A grid search can tune not only numbers but also **which step** a pipeline uses. Write `tune_ridge(X, y, cv)`:

- the pipeline is `Pipeline([("scale", StandardScaler()), ("ridge", Ridge())])`;
- the grid has two entries: `"scale"`: `[StandardScaler(), RobustScaler(), "passthrough"]` (the last one means *no scaling at all*) and `"ridge__alpha"`: `[0.1, 1.0, 10.0]`;
- `GridSearchCV` with `scoring="neg_mean_absolute_error"`, the `cv` you are given (a list of folds), and the default `refit=True`;
- return the **fitted** `GridSearchCV` object.

## Example

```text
search = tune_ridge(X, y, cv)
search.best_params_            # {"ridge__alpha": 1.0, "scale": RobustScaler()}
len(search.cv_results_["params"])    # 9 candidates = 3 x 3
search.predict(X_new)          # the refitted best pipeline
```
