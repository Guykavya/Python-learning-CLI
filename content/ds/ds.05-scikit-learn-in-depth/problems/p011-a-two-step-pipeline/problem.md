# A two-step pipeline

Chapter section 4. A `Pipeline` chains steps so that the whole chain behaves like one model: `fit` fits every step in order, `predict` pushes new rows through every step.

Write `make_ridge_pipeline(alpha)` that returns an **unfitted** pipeline with two steps: a `StandardScaler`, then a `Ridge(alpha=alpha)`. Use `make_pipeline` (the steps are then named `standardscaler` and `ridge`).

## Example

```text
pipe = make_ridge_pipeline(2.0)
pipe.fit(X_train, y_train).predict(X_test)      # scaled with the training mean and std, then Ridge
pipe.get_params()["ridge__alpha"]               # 2.0
```
