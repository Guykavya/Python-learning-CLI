import hashlib
import json
import time
import uuid
from pathlib import Path
from typing import Literal

import joblib
import mlflow
import numpy as np
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

NUM, CAT, TARGET = ["tenure_months", "monthly_spend", "support_tickets"], ["plan", "region"], "churned"


def file_sha256(path, n=16):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:n]


def build_pipeline(params):
    prep = ColumnTransformer([("num", StandardScaler(), NUM), ("cat", OneHotEncoder(handle_unknown="ignore"), CAT)])
    return Pipeline([("prep", prep), ("model", LogisticRegression(C=params["C"], max_iter=1000))])


# ---------- drift statistics (from problems 24, 26 and 28) ----------
def psi_numeric(ref, cur, edges, eps=1e-4):
    p = np.clip(np.histogram(ref, edges)[0] / len(ref), eps, None)
    q = np.clip(np.histogram(cur, edges)[0] / len(cur), eps, None)
    return float(np.sum((q - p) * np.log(q / p)))


def psi_categorical(ref_shares, cur_values, eps=1e-4):
    cats = sorted(set(ref_shares) | set(cur_values))
    p = np.array([ref_shares.get(c, 0.0) for c in cats]).clip(eps)
    q = np.array([np.mean(np.asarray(cur_values) == c) for c in cats]).clip(eps)
    return float(np.sum((q - p) * np.log(q / p)))


class Reference:
    """What 'normal' looked like at training time: decile edges for numbers, category shares, the score distribution."""
    def __init__(self, df, scores, bins=10):
        self.edges = {}
        for c in NUM:
            e = np.unique(np.quantile(df[c], np.linspace(0, 1, bins + 1)))
            e[0], e[-1] = -np.inf, np.inf
            self.edges[c] = e
        self.values = {c: df[c].to_numpy() for c in NUM}
        self.shares = {c: df[c].value_counts(normalize=True).to_dict() for c in CAT}
        e = np.unique(np.quantile(scores, np.linspace(0, 1, bins + 1)))
        e[0], e[-1] = -np.inf, np.inf
        self.score_edges, self.scores = e, np.asarray(scores)


def first_alert_day(statuses, consecutive=2):
    run = 0
    for day, status in enumerate(statuses, 1):
        run = run + 1 if status == "DRIFT" else 0
        if run >= consecutive:
            return day
    return None


# ---------- the service contract (from problem 18) ----------
class Customer(BaseModel):
    model_config = {"extra": "forbid"}

    tenure_months: float = Field(ge=0, le=600)
    monthly_spend: float = Field(ge=0, le=10_000)
    support_tickets: int = Field(ge=0, le=500)
    plan: Literal["basic", "standard", "premium"]
    region: Literal["north", "south", "east", "west"]


class BatchRequest(BaseModel):
    customers: list[Customer] = Field(min_length=1, max_length=1000)


# ---------- the solution ----------
def _split(df, params):
    return train_test_split(df, test_size=params["test_size"], random_state=params["seed"], stratify=df[TARGET])


def train_and_track(params, data_path, model_dir, tracking_uri, experiment="churn"):
    """Train, log to MLflow (params, data hash tag, auc), export model.joblib + meta.json. Returns {'run_id', 'auc', 'version'}."""
    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_experiment(experiment)
    df = pd.read_csv(data_path)
    tr, te = _split(df, params)
    pipe = build_pipeline(params).fit(tr[NUM + CAT], tr[TARGET])
    auc = float(roc_auc_score(te[TARGET], pipe.predict_proba(te[NUM + CAT])[:, 1]))
    with mlflow.start_run() as run:
        mlflow.log_params(params)
        mlflow.set_tag("data_sha256", file_sha256(data_path))
        mlflow.log_metric("auc", auc)
        version = f"run-{run.info.run_id[:8]}"
        model_dir = Path(model_dir)
        model_dir.mkdir(parents=True, exist_ok=True)
        joblib.dump(pipe, model_dir / "model.joblib")
        meta = {"model_name": "churn-model", "model_version": version, "mlflow_run_id": run.info.run_id, "data_sha256": file_sha256(data_path),
                "features": NUM + CAT, "decision_threshold": 0.5, "trained_rows": int(len(tr)), "auc": round(auc, 5)}
        (model_dir / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
        mlflow.log_artifact(str(model_dir / "meta.json"))
    return {"run_id": run.info.run_id, "auc": auc, "version": version}


def reproduce(run_id, data_path, tracking_uri):
    """Repeat a tracked run. RuntimeError('data changed ...') if the data differs. Returns (recorded_auc, new_auc, pipeline)."""
    mlflow.set_tracking_uri(tracking_uri)
    run = mlflow.get_run(run_id)
    if run.data.tags["data_sha256"] != file_sha256(data_path):
        raise RuntimeError("data changed since this run: refusing to claim reproduction")
    p = run.data.params
    params = {"C": float(p["C"]), "seed": int(p["seed"]), "test_size": float(p["test_size"])}
    df = pd.read_csv(data_path)
    tr, te = _split(df, params)
    pipe = build_pipeline(params).fit(tr[NUM + CAT], tr[TARGET])
    return run.data.metrics["auc"], float(roc_auc_score(te[TARGET], pipe.predict_proba(te[NUM + CAT])[:, 1])), pipe


def create_app(model_dir, pred_log):
    """The service: /health, /metadata, /predict, /predict/batch, and one JSON line per scored customer in pred_log."""
    model_dir, pred_log = Path(model_dir), Path(pred_log)
    model = joblib.load(model_dir / "model.joblib")
    meta = json.loads((model_dir / "meta.json").read_text(encoding="utf-8"))
    columns = meta["features"]
    app = FastAPI(title="churn-service", version=meta["model_version"])

    def score(customers):
        frame = pd.DataFrame([c.model_dump() for c in customers])[columns]
        probs = model.predict_proba(frame)[:, 1]
        request_id = uuid.uuid4().hex[:12]
        with open(pred_log, "a", encoding="utf-8") as f:
            for c, p in zip(customers, probs):
                f.write(json.dumps({"ts": time.time(), "request_id": request_id, "model_version": meta["model_version"],
                                    "score": round(float(p), 6), **c.model_dump()}) + "\n")
        return probs

    @app.get("/health")
    def health():
        return {"status": "ok", "model_version": meta["model_version"]}

    @app.get("/metadata")
    def metadata():
        return meta

    @app.post("/predict")
    def predict(customer: Customer):
        p = float(score([customer])[0])
        return {"model_version": meta["model_version"], "churn_probability": round(p, 6), "will_churn": p >= meta["decision_threshold"]}

    @app.post("/predict/batch")
    def predict_batch(req: BatchRequest):
        probs = score(req.customers)
        return {"model_version": meta["model_version"], "churn_probability": [round(float(p), 6) for p in probs]}

    return app


def read_prediction_log(path):
    """The JSONL prediction log as a DataFrame."""
    rows = [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]
    return pd.DataFrame(rows)


def drift_report(ref, window, scores, min_rows=300, psi_alert=0.2):
    """'insufficient data' / 'ok' / 'DRIFT' with the PSI of every feature and of the scores."""
    if len(window) < min_rows:
        return {"status": "insufficient data", "n": len(window), "alerts": []}
    psi = {c: psi_numeric(ref.values[c], window[c].to_numpy(), ref.edges[c]) for c in NUM}
    psi.update({c: psi_categorical(ref.shares[c], window[c].tolist()) for c in CAT})
    alerts = sorted(c for c, v in psi.items() if v > psi_alert)
    return {"status": "DRIFT" if alerts else "ok", "n": len(window), "psi": psi, "alerts": alerts,
            "score_psi": psi_numeric(ref.scores, np.asarray(scores), ref.score_edges)}
