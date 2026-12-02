import pytest

from conftest import file_sha256, run_experiment
from solution import reproduce_mlflow


def test_params_are_converted_back_to_python_values(logged):
    out = reproduce_mlflow(logged["ids"]["logreg"], logged["data"], logged["uri"], run_experiment, logged["X"])
    assert out["params"] == logged["cfg"]["logreg"], f"MLflow gives strings. Convert '0.05' to 0.05, '0' to 0, 'True' to True and keep 'week 3' as text; got {out['params']}."
    assert out["params"]["fast"] is True, "'True' must become the bool True (ast.literal_eval), not stay the string 'True'."
    assert out["params"]["note"] == "week 3", "Text that is not a Python literal ('week 3' is a SyntaxError for literal_eval) must stay a string: catch ValueError and SyntaxError."


@pytest.mark.parametrize("which", ["logreg", "gbm"])
def test_metrics_reproduce_exactly(logged, which):
    out = reproduce_mlflow(logged["ids"][which], logged["data"], logged["uri"], run_experiment, logged["X"])
    assert set(out["metrics"]) == {"auc", "accuracy"}, f"One entry per recorded metric; got {sorted(out['metrics'])}."
    for name, (recorded, new, same) in out["metrics"].items():
        assert recorded == new and same is True, f"{which} {name}: recorded {recorded!r}, refit {new!r}. The parameters were probably not converted to the right types."


@pytest.mark.parametrize("which", ["logreg", "gbm"])
def test_saved_model_and_retrained_model_predict_the_same(logged, which):
    out = reproduce_mlflow(logged["ids"][which], logged["data"], logged["uri"], run_experiment, logged["X"])
    assert out["same_predictions"] is True, "The model.pkl saved at the time and the model retrained from the record must give identical predict_proba."


def test_the_saved_model_is_really_loaded(logged):
    out = reproduce_mlflow(logged["ids"]["mismatch"], logged["data"], logged["uri"], run_experiment, logged["X"])
    assert out["same_predictions"] is False, "This run saved a DIFFERENT model than its parameters rebuild. Download and unpickle model.pkl and compare it with the retrained model; do not compare the retrained model with itself."


def test_changed_data_is_refused_before_training(logged, tmp_path):
    changed = tmp_path / "changed.csv"
    changed.write_bytes(logged["data"].read_bytes().replace(b"basic", b"Basic", 1))
    calls = []

    def spy(params, path):
        calls.append(1)
        return run_experiment(params, path)

    with pytest.raises(ValueError) as err:
        reproduce_mlflow(logged["ids"]["logreg"], changed, logged["uri"], spy, logged["X"])
    msg = str(err.value)
    assert file_sha256(logged["data"]) in msg and file_sha256(changed) in msg, f"Put the recorded hash and the current hash in the message; got: {msg}"
    assert not calls, "Compare the hashes first; train only if the data is unchanged."
