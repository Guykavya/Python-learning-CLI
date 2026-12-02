import os

# Set before NumPy is imported (track notes M2). No network, one BLAS thread, no MLflow hints.
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")
os.environ.setdefault("MLFLOW_ENABLE_ARTIFACTS_PROGRESS_BAR", "false")
os.environ.setdefault("DVC_NO_ANALYTICS", "1")

import contextlib
import datetime as dt
import hashlib
import json
import pathlib
import platform
import shutil
import time

import numpy as np
import pandas as pd
import pytest
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

import warnings

# pandas 3 keeps text in an Arrow-backed dtype; the first string column maps ~1 GB of address space,
# which does not fit next to MLflow under the runner's 1 GiB cap. Plain object columns are enough here.
warnings.filterwarnings("ignore", message=".*infer_string.*")
pd.set_option("future.infer_string", False)

PLANS, REGIONS = ["basic", "standard", "premium"], ["north", "south", "east", "west"]
NUM, CAT, TARGET = ["tenure_months", "monthly_spend", "support_tickets"], ["plan", "region"], "churned"


def make_customers(n, seed=0, spend_shift=1.0, premium_boost=0.0, concept=0.0):
    """Chapter 1.1 generator. Synthetic customers with a KNOWN churn rule.
    spend_shift multiplies spend (data drift), premium_boost moves the premium share up (data drift),
    concept > 0 changes HOW support tickets relate to churn (concept drift)."""
    rng = np.random.default_rng(seed)
    plan = rng.choice(PLANS, n, p=[0.50 - premium_boost, 0.35, 0.15 + premium_boost])
    base = pd.Series(plan).map({"basic": 25.0, "standard": 45.0, "premium": 80.0}).to_numpy()
    spend = (base * rng.lognormal(0.0, 0.30, n) * spend_shift).round(2)
    tenure = rng.gamma(2.0, 12.0, n).round(1)
    tickets = rng.poisson(1.2, n)
    region = rng.choice(REGIONS, n)
    z = -0.7 - 0.035 * tenure + (0.45 - 0.9 * concept) * tickets + 0.008 * (spend - base * spend_shift) + (plan == "premium") * -0.5
    churned = (rng.random(n) < 1 / (1 + np.exp(-z))).astype(int)
    return pd.DataFrame({"customer_id": np.arange(n), "tenure_months": tenure, "monthly_spend": spend, "support_tickets": tickets,
                         "plan": plan, "region": region, TARGET: churned})


def file_sha256(path, n=16):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:n]


class RunHandle:
    def __init__(self, record, folder): self.record, self.folder = record, folder
    def log_metric(self, key, value): self.record["metrics"][key] = float(value)
    def log_artifact(self, path):
        shutil.copy(path, self.folder / pathlib.Path(path).name); self.record["artifacts"].append(pathlib.Path(path).name)


@contextlib.contextmanager
def tracked_run(root, name, params, data_file):
    """Chapter 2.1 tracker."""
    root = pathlib.Path(root); root.mkdir(parents=True, exist_ok=True)
    run_id = f"run{len(list(root.iterdir())) + 1:03d}"
    folder = root / run_id; folder.mkdir()
    record = {"run_id": run_id, "name": name, "started": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
              "params": params, "metrics": {}, "artifacts": [],
              "data": {"file": str(data_file), "sha256": file_sha256(data_file)},
              "env": {"python": platform.python_version(), "scikit-learn": sklearn.__version__, "numpy": np.__version__}}
    t0 = time.time()
    run = RunHandle(record, folder)
    try:
        yield run
        record["status"] = "FINISHED"
    except Exception as e:
        record["status"] = f"FAILED: {e}"; raise
    finally:
        record["seconds"] = round(time.time() - t0, 2)
        (folder / "run.json").write_text(json.dumps(record, indent=2), encoding="utf-8")


def preprocess():
    return ColumnTransformer([("num", StandardScaler(), NUM), ("cat", OneHotEncoder(handle_unknown="ignore"), CAT)])


def run_experiment(params, data_path):
    """Chapter 2.1: the only inputs are params and the data file, which is what makes the run reproducible."""
    d = pd.read_csv(data_path)
    tr, te = train_test_split(d, test_size=params["test_size"], random_state=params["seed"], stratify=d[TARGET])
    if params["model"] == "logreg":
        model = LogisticRegression(C=params["C"], max_iter=1000)
    else:
        model = GradientBoostingClassifier(n_estimators=params["n_estimators"], max_depth=params["max_depth"], learning_rate=0.1, random_state=params["seed"])
    pipe = Pipeline([("prep", preprocess()), ("model", model)]).fit(tr[NUM + CAT], tr[TARGET])
    p = pipe.predict_proba(te[NUM + CAT])[:, 1]
    return pipe, {"auc": roc_auc_score(te[TARGET], p), "accuracy": float(((p > 0.5) == te[TARGET]).mean())}


@pytest.fixture
def tracked(tmp_path):
    """A data file and two finished runs recorded with the chapter's tracker."""
    data_file = tmp_path / "customers.csv"
    make_customers(2000, seed=0).to_csv(data_file, index=False)
    root = tmp_path / "runs"
    configs = [dict(model="logreg", C=0.05, seed=0, test_size=0.25),
               dict(model="gbm", n_estimators=20, max_depth=2, seed=0, test_size=0.25)]
    for i, cfg in enumerate(configs):
        with tracked_run(root, f"exp{i}", cfg, data_file) as run:
            _, m = run_experiment(cfg, data_file)
            for k, v in m.items():
                run.log_metric(k, v)
    return root, data_file, configs
