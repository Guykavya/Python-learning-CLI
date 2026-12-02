import os

# Set before NumPy is imported (track notes M2). No network, one BLAS thread, no MLflow hints.
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")
os.environ.setdefault("MLFLOW_ENABLE_ARTIFACTS_PROGRESS_BAR", "false")
os.environ.setdefault("DVC_NO_ANALYTICS", "1")

import hashlib
import pickle

import mlflow
import numpy as np
import pandas as pd
import pytest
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


def preprocess():
    return ColumnTransformer([("num", StandardScaler(), NUM), ("cat", OneHotEncoder(handle_unknown="ignore"), CAT)])


def run_experiment(params, data_path):
    """Chapter 2.1. Needs the TYPED params: C a float, seed an int, test_size a float."""
    assert isinstance(params["seed"], int) and isinstance(params["test_size"], float), f"params were not converted back to Python types: {params}"
    d = pd.read_csv(data_path)
    tr, te = train_test_split(d, test_size=params["test_size"], random_state=params["seed"], stratify=d[TARGET])
    if params["model"] == "logreg":
        model = LogisticRegression(C=params["C"], max_iter=1000)
    else:
        model = GradientBoostingClassifier(n_estimators=params["n_estimators"], max_depth=params["max_depth"], learning_rate=0.1, random_state=params["seed"])
    pipe = Pipeline([("prep", preprocess()), ("model", model)]).fit(tr[NUM + CAT], tr[TARGET])
    p = pipe.predict_proba(te[NUM + CAT])[:, 1]
    return pipe, {"auc": roc_auc_score(te[TARGET], p), "accuracy": float(((p > 0.5) == te[TARGET]).mean())}


def new_store(folder):
    uri = "sqlite:///" + (folder / "mlflow.db").as_posix()
    mlflow.set_tracking_uri(uri)
    mlflow.create_experiment("churn", artifact_location=(folder / "artifacts").as_uri())
    return uri


def log_experiment(uri, data_file, params, run_name, model_override=None, tmp=None):
    """Log one run the way the chapter does, but with a pickled model file (log_artifact) instead of mlflow.sklearn.log_model."""
    mlflow.set_tracking_uri(uri)
    mlflow.set_experiment("churn")
    with mlflow.start_run(run_name=run_name) as r:
        mlflow.log_params(params)
        mlflow.set_tags({"data_sha256": file_sha256(data_file), "dataset": "customers.csv"})
        pipe, m = run_experiment(params, data_file)
        mlflow.log_metrics(m)
        pkl = tmp / f"{run_name}.pkl"
        pkl.write_bytes(pickle.dumps(model_override or pipe))
        mlflow.log_artifact(str(pkl))
        # the artifact must be called model.pkl: copy under that name inside a folder of its own
        folder = tmp / f"art_{run_name}"
        folder.mkdir()
        (folder / "model.pkl").write_bytes(pkl.read_bytes())
        mlflow.log_artifact(str(folder / "model.pkl"))
    return r.info.run_id


@pytest.fixture(scope="module")
def logged(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("repro")
    data_file = tmp / "customers.csv"
    make_customers(2000, seed=0).to_csv(data_file, index=False)
    uri = new_store(tmp)
    cfg_logreg = dict(model="logreg", C=0.05, seed=0, test_size=0.25, fast=True, note="week 3")
    cfg_gbm = dict(model="gbm", n_estimators=20, max_depth=2, seed=0, test_size=0.25, fast=False, note="gbm")
    ids = {"logreg": log_experiment(uri, data_file, cfg_logreg, "logreg", tmp=tmp),
           "gbm": log_experiment(uri, data_file, cfg_gbm, "gbm", tmp=tmp)}
    # a run whose saved model is NOT what its parameters rebuild (somebody saved a different model)
    other = Pipeline([("prep", preprocess()), ("model", LogisticRegression(C=50.0, max_iter=1000))]).fit(
        make_customers(500, seed=3)[NUM + CAT], make_customers(500, seed=3)[TARGET])
    ids["mismatch"] = log_experiment(uri, data_file, cfg_logreg, "mismatch", model_override=other, tmp=tmp)
    X = make_customers(300, seed=9)[NUM + CAT]
    return {"uri": uri, "data": data_file, "ids": ids, "X": X, "tmp": tmp, "cfg": {"logreg": cfg_logreg, "gbm": cfg_gbm}}
