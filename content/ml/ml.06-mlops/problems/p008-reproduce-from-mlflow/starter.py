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


def reproduce_mlflow(run_id, data_path, tracking_uri, train_fn, X):
    """Rebuild a past run from its MLflow record. See the problem statement for the return value."""
    return {}
