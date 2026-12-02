## Approach

Reproduction from MLflow has the same shape as the by-hand version: **check the data, rebuild the settings, retrain, compare**. Two
things are new. First, MLflow stores parameters as text, so each one must be turned back into the value the training code expects;
`ast.literal_eval` does it for every Python literal (numbers, `True`, `None`, lists), and anything else (`gbm`, `week 3`) is kept as a
string. Second, the run has a saved model: comparing it with the retrained one shows whether the saved file and the recorded settings
still agree.

## Code

```python
def _typed(value):
    try:
        return ast.literal_eval(value)
    except (ValueError, SyntaxError):
        return value


def reproduce_mlflow(run_id, data_path, tracking_uri, train_fn, X):
    mlflow.set_tracking_uri(tracking_uri)
    run = mlflow.get_run(run_id)
    params = {k: _typed(v) for k, v in run.data.params.items()}
    recorded_hash, now = run.data.tags["data_sha256"], file_sha256(data_path)
    if recorded_hash != now:
        raise ValueError(f"data changed since this run: recorded {recorded_hash}, now {now}")
    new_model, new_metrics = train_fn(params, data_path)
    with tempfile.TemporaryDirectory() as tmp:
        local = mlflow.artifacts.download_artifacts(run_id=run_id, artifact_path="model.pkl", dst_path=tmp)
        with open(local, "rb") as f:
            saved_model = pickle.load(f)
    ...
```

## Complexity

One training run, one artifact download, one prediction on `X` per model.

## Another way

The chapter hard-codes which keys are floats and which are ints. That breaks silently when someone adds a parameter. Logging the
parameters also as a JSON artifact (`mlflow.log_dict(params, "params.json")`) keeps the types and makes the conversion unnecessary,
at the price of one more file to keep in sync. Remember too that unpickling runs code: only load model files you made.
