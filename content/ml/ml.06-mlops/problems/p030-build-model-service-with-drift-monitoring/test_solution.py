import json

import joblib
import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from conftest import CUSTOMER_FIELDS, DAYS, DRIFT_FROM, PARAMS, ROWS_PER_DAY, day_traffic, make_customers, new_store
from solution import Reference, create_app, drift_report, file_sha256, first_alert_day, read_prediction_log, reproduce, train_and_track


@pytest.fixture(scope="module")
def tracked(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("p30")
    train_csv = tmp / "train.csv"
    make_customers(4000, seed=0).to_csv(train_csv, index=False)
    uri = new_store(tmp)
    rec = train_and_track(PARAMS, train_csv, tmp / "model_v1", uri)
    return {"tmp": tmp, "csv": train_csv, "uri": uri, "rec": rec, "model_dir": tmp / "model_v1"}


@pytest.fixture(scope="module")
def served(tracked):
    log = tracked["tmp"] / "predictions.jsonl"
    client = TestClient(create_app(tracked["model_dir"], log))
    for day in range(1, DAYS + 1):
        r = client.post("/predict/batch", json={"customers": day_traffic(day).to_dict("records")})
        assert r.status_code == 200, f"day {day}: /predict/batch returned {r.status_code}: {r.text[:200]}"
    return {"client": client, "log": log}


@pytest.fixture(scope="module")
def monitored(tracked, served):
    logged = read_prediction_log(served["log"])
    train_df = pd.read_csv(tracked["csv"])
    pipe = joblib.load(tracked["model_dir"] / "model.joblib")
    ref = Reference(train_df, pipe.predict_proba(train_df[CUSTOMER_FIELDS])[:, 1])
    reports = []
    for i in range(DAYS):
        day = logged.iloc[i * ROWS_PER_DAY:(i + 1) * ROWS_PER_DAY]
        reports.append(drift_report(ref, day[CUSTOMER_FIELDS], day["score"]))
    return {"logged": logged, "ref": ref, "reports": reports}


# ---------- 1. track ----------
def test_training_is_tracked_in_mlflow(tracked):
    import mlflow
    rec = tracked["rec"]
    assert set(rec) == {"run_id", "auc", "version"}, f"Return {{'run_id', 'auc', 'version'}}; got {sorted(rec)}."
    assert 0.55 < rec["auc"] < 0.85, f"The test AUC of a logistic regression on this data is about 0.65-0.70; got {rec['auc']}. Split with stratify and the given seed."
    assert rec["version"] == f"run-{rec['run_id'][:8]}", "version is 'run-' plus the first 8 characters of the run id."
    mlflow.set_tracking_uri(tracked["uri"])
    run = mlflow.get_run(rec["run_id"])
    assert run.data.params == {"C": "0.05", "seed": "0", "test_size": "0.25"}, f"Log the params dict with mlflow.log_params; got {run.data.params}."
    assert run.data.tags["data_sha256"] == file_sha256(tracked["csv"]), "Set the tag data_sha256 to file_sha256(data_path)."
    assert run.data.metrics["auc"] == rec["auc"], "Log the metric auc."


def test_the_model_folder_describes_itself(tracked):
    meta = json.loads((tracked["model_dir"] / "meta.json").read_text(encoding="utf-8"))
    rec = tracked["rec"]
    assert meta["model_version"] == rec["version"] and meta["mlflow_run_id"] == rec["run_id"], "meta.json carries the version and the MLflow run id."
    assert meta["data_sha256"] == file_sha256(tracked["csv"]), "meta.json carries the data hash."
    assert meta["features"] == CUSTOMER_FIELDS and meta["decision_threshold"] == 0.5 and meta["model_name"] == "churn-model", "features, decision_threshold and model_name are fixed by the statement."
    assert meta["trained_rows"] == 3000 and meta["auc"] == round(rec["auc"], 5), "trained_rows is the size of the training part (4000 * 0.75); auc is rounded to 5 decimals."
    assert (tracked["model_dir"] / "model.joblib").exists(), "Export model.joblib next to meta.json."


def test_reproduce_gives_the_same_auc_and_the_same_scores(tracked):
    recorded, new, pipe = reproduce(tracked["rec"]["run_id"], tracked["csv"], tracked["uri"])
    assert recorded == new == tracked["rec"]["auc"], f"The refit must reproduce the AUC exactly: recorded {recorded}, new {new}."
    saved = joblib.load(tracked["model_dir"] / "model.joblib")
    X = make_customers(200, seed=77)[CUSTOMER_FIELDS]
    assert np.allclose(saved.predict_proba(X), pipe.predict_proba(X), atol=1e-12), "The reproduced pipeline must give the same scores as the exported model."


def test_reproduce_refuses_changed_data(tracked, tmp_path):
    changed = tmp_path / "changed.csv"
    changed.write_bytes(tracked["csv"].read_bytes().replace(b"basic", b"Basic", 1))
    with pytest.raises(RuntimeError, match="data changed"):
        reproduce(tracked["rec"]["run_id"], changed, tracked["uri"])


# ---------- 2. serve and log ----------
def test_the_service_answers_and_identifies_the_model(tracked, served):
    c = served["client"]
    assert c.get("/health").json() == {"status": "ok", "model_version": tracked["rec"]["version"]}, "/health returns the status and the model version."
    assert c.get("/metadata").json()["data_sha256"] == file_sha256(tracked["csv"]), "/metadata is meta.json."
    good = day_traffic(1).iloc[0].to_dict()
    assert c.post("/predict", json=good).status_code == 200 and c.post("/predict", json={**good, "plan": "gold"}).status_code == 422, "/predict works, and a bad plan is rejected with 422."


def test_every_scored_customer_is_logged_with_its_model_version(tracked, served, monitored):
    logged = monitored["logged"]
    assert len(logged) >= DAYS * ROWS_PER_DAY, f"One line per scored customer: expected at least {DAYS * ROWS_PER_DAY} lines, got {len(logged)}."
    assert {"ts", "request_id", "model_version", "score", *CUSTOMER_FIELDS} <= set(logged.columns), f"Log fields missing; columns are {list(logged.columns)}."
    assert (logged.model_version == tracked["rec"]["version"]).all(), "Every line carries the model version."
    assert logged.score.between(0, 1).all(), "score is a probability."
    first_day = logged.iloc[:ROWS_PER_DAY]
    assert first_day.request_id.nunique() == 1, "One request id per request: the 500 customers of one batch share it."
    pipe = joblib.load(tracked["model_dir"] / "model.joblib")
    offline = pipe.predict_proba(day_traffic(1))[:, 1]
    assert np.abs(first_day.score.to_numpy() - offline).max() <= 1e-5, "The logged score must be the score the service returned (parity with the offline pipeline); log in the order of the request."


# ---------- 3. monitor ----------
def test_no_false_alarm_before_the_price_change(monitored):
    statuses = [r["status"] for r in monitored["reports"]]
    assert statuses[:DRIFT_FROM - 1] == ["ok"] * (DRIFT_FROM - 1), f"Days 1-14 are the training world and must be 'ok'; got {statuses[:DRIFT_FROM - 1]}."


def test_the_first_alert_day_and_the_cause(monitored):
    statuses = [r["status"] for r in monitored["reports"]]
    day = first_alert_day(statuses)
    assert day is not None and 15 <= day <= 17, f"The price change starts on day 15; two DRIFT days in a row should complete on day 16 (15-17 allowed); got {day}. Statuses from day 13: {statuses[12:18]}."
    for r in monitored["reports"][DRIFT_FROM - 1:]:
        if r["status"] == "DRIFT":
            assert "monthly_spend" in r["alerts"] and "support_tickets" not in r["alerts"], f"The alert must name monthly_spend and not support_tickets; got {r['alerts']}."


def test_a_small_window_is_refused(monitored):
    day = monitored["logged"].iloc[:120]
    r = drift_report(monitored["ref"], day[CUSTOMER_FIELDS], day["score"])
    assert r["status"] == "insufficient data" and r["n"] == 120 and r["alerts"] == [], f"A 120-row window is below min_rows=300: {r}."
