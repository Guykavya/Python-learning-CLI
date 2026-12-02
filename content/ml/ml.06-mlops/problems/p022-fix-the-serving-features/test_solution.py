import numpy as np
import pytest
from fastapi.testclient import TestClient

from conftest import OnlyPredictProba, assert_parity
from solution import create_app


def test_parity_on_the_golden_rows(pipeline, meta, golden):
    frame, offline = golden
    worst = assert_parity(TestClient(create_app(pipeline, meta)), frame, offline, atol=1e-5)
    assert worst <= 1e-5, "The service must score like the offline pipeline (max difference below 1e-5)."


def test_single_predictions_match_the_pipeline(pipeline, meta, golden):
    frame, offline = golden
    client = TestClient(create_app(pipeline, meta))
    for i in range(12):
        body = client.post("/predict", json=frame.iloc[i].to_dict()).json()
        assert abs(body["churn_probability"] - offline[i]) <= 1e-5, f"/predict row {i}: service {body['churn_probability']} against offline {offline[i]:.6f}. The single route uses the same helper as the batch route."


def test_the_fix_reuses_the_pipeline_instead_of_repairing_a_copy(pipeline, meta, golden):
    frame, offline = golden
    client = TestClient(create_app(OnlyPredictProba(pipeline), meta))
    resp = client.post("/predict/batch", json={"customers": frame.head(20).to_dict("records")})
    assert resp.status_code == 200, "With a model that only offers predict_proba the service must still work: do not reach into named_steps, call model.predict_proba on a DataFrame."
    assert np.abs(np.array(resp.json()["churn_probability"]) - offline[:20]).max() <= 1e-5, "Scores differ from the offline pipeline."


def test_the_parity_test_catches_a_units_bug_upstream(pipeline, meta, golden):
    frame, offline = golden
    client = TestClient(create_app(pipeline, meta))
    with pytest.raises(AssertionError, match="serving differs from training"):
        assert_parity(client, frame.assign(monthly_spend=frame.monthly_spend * 1.5), offline)


def test_the_answers_keep_their_shape(pipeline, meta, golden):
    frame, _ = golden
    client = TestClient(create_app(pipeline, meta))
    assert client.get("/health").json() == {"status": "ok", "model_version": "v1"}, "The /health answer must keep its shape: status 'ok' and the model_version, nothing else."
    one = client.post("/predict", json=frame.iloc[0].to_dict()).json()
    assert set(one) == {"model_version", "churn_probability", "will_churn"}, f"Keep the response keys of /predict; got {sorted(one)}."
    many = client.post("/predict/batch", json={"customers": frame.head(3).to_dict("records")}).json()
    assert set(many) == {"model_version", "churn_probability"} and len(many["churn_probability"]) == 3, "Keep the response of /predict/batch."
