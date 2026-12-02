import copy

import numpy as np
import pytest
from fastapi.testclient import TestClient

from solution import create_app


@pytest.fixture
def client(fitted):
    model, meta = fitted
    return TestClient(create_app(model, copy.deepcopy(meta)))


def rows(frame):
    return frame.to_dict("records")


def test_health_and_metadata(client, fitted):
    _, meta = fitted
    assert client.get("/health").json() == {"status": "ok", "model_version": "v7"}, "/health answers {'status': 'ok', 'model_version': <version from meta>}."
    got = client.get("/metadata").json()
    assert got["model_version"] == "v7" and got["data_sha256"] == "fdd7ed8b31aec4de", "/metadata must expose the model version and the data hash from meta."
    assert got == meta, "/metadata returns the meta dict as it is."


def test_predict_matches_the_offline_pipeline(client, fitted, customers):
    model, _ = fitted
    offline = model.predict_proba(customers)[:, 1]
    for row, expected in zip(rows(customers)[:10], offline[:10]):
        r = client.post("/predict", json=row)
        assert r.status_code == 200, f"/predict returned {r.status_code}: {r.text[:200]}"
        body = r.json()
        assert abs(body["churn_probability"] - expected) <= 1e-6, f"Service {body['churn_probability']} against offline {expected:.6f}: build the frame with the features in meta['features'] order and call model.predict_proba."
        assert body["model_version"] == "v7", "Every answer carries the model version."
        assert body["will_churn"] is bool(body["churn_probability"] >= 0.5) or abs(body["churn_probability"] - 0.5) < 1e-6, "will_churn is p >= decision_threshold."


def test_batch_equals_single_scores_in_order(client, customers):
    batch = client.post("/predict/batch", json={"customers": rows(customers)}).json()
    assert batch["model_version"] == "v7" and len(batch["churn_probability"]) == len(customers), "One probability per customer, plus the model version."
    singles = [client.post("/predict", json=r).json()["churn_probability"] for r in rows(customers)]
    assert batch["churn_probability"] == singles, "A batch must give exactly the same scores as the same customers one by one, in the same order."


def test_batch_matches_the_offline_pipeline(client, fitted, customers):
    model, _ = fitted
    got = np.array(client.post("/predict/batch", json={"customers": rows(customers)}).json()["churn_probability"])
    assert np.abs(got - model.predict_proba(customers)[:, 1]).max() <= 1e-6, "Batch scores must agree with the offline pipeline to 6 decimals."


def test_probabilities_are_rounded_to_six_decimals(client, customers):
    p = client.post("/predict", json=rows(customers)[0]).json()["churn_probability"]
    assert p == round(p, 6), "Round churn_probability to 6 decimals."


def test_the_threshold_comes_from_meta(fitted, customers):
    model, meta = fitted
    for threshold, expected in ((0.0, True), (1.01, False)):
        client = TestClient(create_app(model, {**meta, "decision_threshold": threshold}))
        assert client.post("/predict", json=rows(customers)[0]).json()["will_churn"] is expected, f"With decision_threshold={threshold}, will_churn must be {expected}."


def test_bad_requests_are_still_rejected(client, customers):
    good = rows(customers)[0]
    assert client.post("/predict", json={**good, "plan": "gold"}).status_code == 422, "Use the Customer model as the body so that a bad plan gives 422."
    assert client.post("/predict/batch", json={"customers": []}).status_code == 422, "Use BatchRequest for the batch route."


def test_key_order_in_the_json_does_not_matter(client, customers):
    row = rows(customers)[3]
    reversed_row = dict(reversed(list(row.items())))
    a = client.post("/predict", json=row).json()["churn_probability"]
    b = client.post("/predict", json=reversed_row).json()["churn_probability"]
    assert a == b, "The columns given to the model must come from meta['features'], not from the order of the JSON keys."
