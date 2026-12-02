import mlflow
import pytest
from mlflow import MlflowClient

from conftest import new_store
from solution import best_run, log_run


@pytest.fixture
def logged(uri):
    ids = {
        "peak": log_run(uri, "churn", "peak", {"C": 1.0, "model": "logreg"}, [0.50, 0.95, 0.60], {"note": "peaked early", "rows": [1, 2]}),
        "flat": log_run(uri, "churn", "flat", {"C": 0.1, "model": "logreg"}, [0.70, 0.70, 0.70], {"note": "flat"}),
        "low": log_run(uri, "churn", "low", {"C": 5.0, "model": "gbm"}, [0.40], {"note": "low"}),
    }
    return uri, ids


def test_log_run_returns_the_run_id_and_logs_params(logged):
    uri, ids = logged
    run = mlflow.get_run(ids["peak"])
    assert run.data.params == {"C": "1.0", "model": "logreg"}, f"log_params(params) must store every parameter (MLflow returns strings); got {run.data.params}."
    assert run.data.tags["mlflow.runName"] == "peak", "Start the run with run_name=run_name."
    assert run.info.run_id == ids["peak"], "Return run.info.run_id of the run you logged to."


def test_one_metric_value_per_step(logged):
    uri, ids = logged
    hist = MlflowClient().get_metric_history(ids["peak"], "auc")
    assert [(m.step, m.value) for m in sorted(hist, key=lambda m: m.step)] == [(0, 0.50), (1, 0.95), (2, 0.60)], "Call mlflow.log_metric('auc', value, step=i) once for each i: the history keeps every step."


def test_summary_is_stored_as_a_json_artifact(logged):
    uri, ids = logged
    got = mlflow.artifacts.load_dict(f"runs:/{ids['peak']}/summary.json")
    assert got == {"note": "peaked early", "rows": [1, 2]}, "Use mlflow.log_dict(summary, 'summary.json') inside the run."


def test_runs_are_in_the_named_experiment(logged):
    uri, ids = logged
    runs = mlflow.search_runs(experiment_names=["churn"], output_format="list")
    assert sorted(r.info.run_id for r in runs) == sorted(ids.values()), "All three runs belong to the experiment 'churn' (mlflow.set_experiment)."


def test_best_run_uses_the_latest_value_not_the_peak(logged):
    uri, ids = logged
    assert best_run(uri, "churn", "auc") == ids["flat"], "metrics.auc is the LATEST step: 'flat' ends at 0.70, 'peak' ends at 0.60 (its 0.95 was at step 1)."


def test_lower_is_better(logged):
    uri, ids = logged
    assert best_run(uri, "churn", "auc", higher_is_better=False) == ids["low"], "higher_is_better=False must order ascending: the lowest latest value is 0.40."


def test_no_run_has_the_metric(logged):
    uri, ids = logged
    assert best_run(uri, "churn", "f1") is None, "When no run has the metric, return None: search_runs still lists the runs, but without the value."


def test_a_run_without_the_metric_never_wins(uri):
    log_run(uri, "e", "with", {"x": 1}, [0.1], {})
    mlflow.set_tracking_uri(uri)
    mlflow.set_experiment("e")
    with mlflow.start_run(run_name="without") as r:
        mlflow.log_param("x", 2)
    for hib in (True, False):
        got = best_run(uri, "e", "auc", higher_is_better=hib)
        assert got is not None and got != r.info.run_id, "A run that never logged the metric must not be returned as the best."
