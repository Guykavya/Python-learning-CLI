import ast
import hashlib
import pickle
import tempfile

import mlflow
import numpy as np


def file_sha256(path, n=16):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:n]


def _typed(value):
    try:
        return ast.literal_eval(value)
    except (ValueError, SyntaxError):
        return value


def reproduce_mlflow(run_id, data_path, tracking_uri, train_fn, X):
    """Rebuild a past run from its MLflow record. See the problem statement for the return value."""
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
    metrics = {k: (v, new_metrics[k], v == new_metrics[k]) for k, v in run.data.metrics.items()}
    same = np.array_equal(saved_model.predict_proba(X)[:, 1], new_model.predict_proba(X)[:, 1])
    return {"params": params, "metrics": metrics, "same_predictions": bool(same)}
