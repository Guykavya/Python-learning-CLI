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


# ---------- YOUR PART ----------
def train_and_track(params, data_path, model_dir, tracking_uri, experiment="churn"):
    """Train, log to MLflow (params, data hash tag, auc), export model.joblib + meta.json. Returns {'run_id', 'auc', 'version'}."""
    raise NotImplementedError("write train_and_track")


def reproduce(run_id, data_path, tracking_uri):
    """Repeat a tracked run. RuntimeError('data changed ...') if the data differs. Returns (recorded_auc, new_auc, pipeline)."""
    raise NotImplementedError("write reproduce")


def create_app(model_dir, pred_log):
    """The service: /health, /metadata, /predict, /predict/batch, and one JSON line per scored customer in pred_log."""
    raise NotImplementedError("write create_app")


def read_prediction_log(path):
    """The JSONL prediction log as a DataFrame."""
    raise NotImplementedError("write read_prediction_log")


def drift_report(ref, window, scores, min_rows=300, psi_alert=0.2):
    """'insufficient data' / 'ok' / 'DRIFT' with the PSI of every feature and of the scores."""
    raise NotImplementedError("write drift_report")
