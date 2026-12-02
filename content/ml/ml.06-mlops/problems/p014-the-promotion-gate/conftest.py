import os

# Set before NumPy is imported (track notes M2). No network, one BLAS thread, no MLflow hints.
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")
os.environ.setdefault("MLFLOW_ENABLE_ARTIFACTS_PROGRESS_BAR", "false")
os.environ.setdefault("DVC_NO_ANALYTICS", "1")

import numpy as np
import pandas as pd
import pytest


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


class ScoreModel:
    """A fake model: the scores are fixed in advance; X['row'] says which row each request is."""
    def __init__(self, scores):
        self.scores = np.asarray(scores)

    def predict_proba(self, X):
        p = self.scores[np.asarray(X["row"])]
        return np.column_stack([1 - p, p])


class StepClock:
    """A fake clock: every start/end pair of calls measures exactly `ms` milliseconds. No real time passes."""
    def __init__(self, ms):
        self.ms, self.calls, self.base = ms, 0, 0.0

    def __call__(self):
        self.calls += 1
        if self.calls % 2 == 1:
            return self.base
        self.base += 100.0
        return self.base - 100.0 + self.ms / 1000.0


def make_world(seed, n=2000):
    """Labels from a known risk score s. 'good' is calibrated and strong; 'weak' is calibrated-ish but noisy."""
    rng = np.random.default_rng(seed)
    s = rng.normal(size=n) * 1.5
    y = (rng.random(n) < sigmoid(s)).astype(int)
    good = sigmoid(s)
    weak = sigmoid(0.35 * s + 0.8 * rng.normal(size=n))
    X = pd.DataFrame({"row": np.arange(n)})
    return X, y, good, weak


@pytest.fixture(params=[0, 1, 2])
def world(request):
    return make_world(request.param)
