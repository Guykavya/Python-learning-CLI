- **Fixing only the units** (removing `* 100`): the plan columns are still in the wrong order. Parity still fails, with a smaller
  difference (the chapter measured 0.18 for the order bug alone). Fix both, or better, remove the copy.
- **Hard-coding the new order** (`["basic", "premium", "standard"]`): correct today, wrong after the next retraining with a new plan.
- **Keeping `named_steps` in the fix**: the test model has only `predict_proba`. The fix must not know the pipeline's inside.
- **Passing a NumPy array** instead of the DataFrame with the right columns: the `ColumnTransformer` was fitted on column names.
- **Changing the routes or the response keys** while fixing the helper: clients of the service would break.
