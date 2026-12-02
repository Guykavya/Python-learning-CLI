# Reproduce from MLflow

Chapter section 2.4. Everything needed to repeat a run is in the run: its parameters, the data-hash tag, the metrics and the model
file. But MLflow returns every parameter as a **string**. Write
`reproduce_mlflow(run_id, data_path, tracking_uri, train_fn, X)`:

1. `mlflow.set_tracking_uri(tracking_uri)` and read the run with `mlflow.get_run(run_id)`;
2. **convert the parameters back to Python values**: `"0.05"` becomes `0.05`, `"3"` becomes `3`, `"True"` becomes `True`, and text
   such as `"gbm"` or `"week 3"` stays a string. (`ast.literal_eval` converts what is a Python literal and raises `ValueError` or
   `SyntaxError` for everything else: catch both and keep the string);
3. if the tag `data_sha256` of the run differs from `file_sha256(data_path)` (already in `solution.py`), raise `ValueError` with both
   hashes in the message, **before** training anything;
4. call `train_fn(params, data_path)`; it returns `(model, metrics)`;
5. download the run's artifact `model.pkl` (`mlflow.artifacts.download_artifacts(run_id=..., artifact_path="model.pkl", dst_path=...)`,
   `dst_path` a temporary folder) and unpickle it: this is the model that was saved **at that time**;
6. return a dict with
   - `"params"`: the converted parameters,
   - `"metrics"`: for each recorded metric `(recorded, new, same)` with `same = recorded == new`,
   - `"same_predictions"`: `True` if the saved model and the retrained model give **exactly** the same
     `predict_proba(X)[:, 1]` (`np.array_equal`).

The test logs its runs with the chapter's experiment function and `mlflow.log_artifact` of a pickle (never `mlflow.sklearn.log_model`:
it does not fit in the runner's memory limit).

## Example

```python
>>> out = reproduce_mlflow(run_id, data_path, uri, train_fn, X)
>>> out["params"]
{'model': 'logreg', 'C': 0.05, 'seed': 0, 'test_size': 0.25, 'fast': True, 'note': 'week 3'}
>>> out["same_predictions"]
True
```
