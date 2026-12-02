import os

# Set before NumPy is imported (track notes M2). No network, one BLAS thread, no MLflow hints.
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")
os.environ.setdefault("MLFLOW_ENABLE_ARTIFACTS_PROGRESS_BAR", "false")
os.environ.setdefault("DVC_NO_ANALYTICS", "1")

import mlflow
import pytest


def new_store(folder, experiments=("churn", "e")):
    """A private SQLite tracking store with its own artifact folder (MLflow 3: the plain file store is in
    maintenance mode, and a new experiment would otherwise write artifacts into ./mlruns)."""
    uri = "sqlite:///" + (folder / "mlflow.db").as_posix()
    mlflow.set_tracking_uri(uri)
    for name in experiments:
        mlflow.create_experiment(name, artifact_location=(folder / "artifacts" / name).as_uri())
    return uri


@pytest.fixture
def uri(tmp_path):
    return new_store(tmp_path)
