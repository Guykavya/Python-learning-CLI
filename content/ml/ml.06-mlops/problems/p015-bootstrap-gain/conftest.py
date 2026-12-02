import os

# Set before NumPy is imported (track notes M2). No network, one BLAS thread, no MLflow hints.
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")
os.environ.setdefault("MLFLOW_ENABLE_ARTIFACTS_PROGRESS_BAR", "false")
os.environ.setdefault("DVC_NO_ANALYTICS", "1")

import numpy as np
import pytest
from sklearn.metrics import roc_auc_score


def make_scores(seed, n=1000):
    """Labels with 30% positives; 'strong' ranks them well, 'weak' is random noise."""
    rng = np.random.default_rng(seed)
    y = (rng.random(n) < 0.3).astype(int)
    strong = np.clip(y * 0.35 + rng.random(n) * 0.65, 0, 1)
    weak = rng.random(n)
    return y, strong, weak


@pytest.fixture(params=[0, 1, 2])
def scores(request):
    return make_scores(request.param)
