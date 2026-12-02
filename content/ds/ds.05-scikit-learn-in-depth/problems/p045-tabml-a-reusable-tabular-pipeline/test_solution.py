import copy
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from conftest import cached
from solution import Config, Predictor, build_pipeline, fingerprint, make_estimator, save, train

HERE = Path(__file__).resolve().parent


def trained_reg(table, reg_cfg):
    return cached("reg", lambda: train(reg_cfg, table))


def trained_clf(clf_table, clf_cfg):
    return cached("clf", lambda: train(clf_cfg, clf_table))


# ---------------------------------------------------------------- estimator and pipeline
def test_make_estimator_choices_and_error():
    for model, name in [("linear", "Ridge"), ("forest", "RandomForestRegressor"), ("hgb", "HistGradientBoostingRegressor")]:
        est = make_estimator(Config(target="y", numeric=["a"], model=model))
        assert type(est).__name__ == name, f"model={model!r} must give a {name} for regression; got {type(est).__name__}."
    assert type(make_estimator(Config(target="y", numeric=["a"], model="linear", task="classification"))).__name__ == "LogisticRegression", "a classification task with model=linear must give a LogisticRegression."
    wrapped = make_estimator(Config(target="y", numeric=["a"], model="linear", log_target=True))
    assert type(wrapped).__name__ == "TransformedTargetRegressor", "log_target=True wraps a regression estimator in TransformedTargetRegressor."
    with pytest.raises(ValueError, match="unknown model"):
        make_estimator(Config(target="y", numeric=["a"], model="svm"))


def test_build_pipeline_structure(reg_cfg):
    pipe = build_pipeline(reg_cfg)
    assert isinstance(pipe, Pipeline) and [n for n, _ in pipe.steps] == ["prep", "model"], "Pipeline with the steps 'prep' and 'model'."
    prep = pipe["prep"]
    assert isinstance(prep, ColumnTransformer) and prep.remainder == "drop" and prep.sparse_threshold == 0, "the preprocessing must be a ColumnTransformer with remainder='drop' and sparse_threshold=0, so the output is dense."
    assert [t[0] for t in prep.transformers] == ["num", "low", "high", "text_description"], f"branch names in order; got {[t[0] for t in prep.transformers]}."
    only_num = build_pipeline(Config(target="y", numeric=["a", "b"]))
    assert [t[0] for t in only_num["prep"].transformers] == ["num"], "a branch whose column list is empty must be skipped."


def test_unlisted_columns_cannot_reach_the_model(table, reg_cfg):
    model, _ = trained_reg(table, reg_cfg)
    X = table[reg_cfg.features].head(30)
    extra = X.assign(price_lakh=999.0, surprise="x")
    np.testing.assert_allclose(model.predict(extra), model.predict(X), err_msg="columns that are in no list of the Config must not influence the prediction (remainder='drop').")


# ---------------------------------------------------------------- train and the report
def test_report_layout(table, reg_cfg):
    model, rep = trained_reg(table, reg_cfg)
    assert set(rep) == {"config", "data", "environment", "cv_dev", "test", "test_baseline"}, f"report keys; got {sorted(rep)}."
    assert rep["config"]["seed"] == 3 and rep["config"]["model"] == "linear", "the report must record the config used: the seed and the model name."
    d = rep["data"]
    assert d["rows"] == 700 and d["train_rows"] == 560 and d["test_rows"] == 140, f"data counts from test_size=0.2: got {d}."
    assert d["fingerprint"] == fingerprint(table), "fingerprint of the whole table that was given."
    assert rep["environment"]["sklearn"] == sklearn.__version__, "the report must record the sklearn version in use."
    assert set(rep["test"]) == {"mae", "r2"} and set(rep["test_baseline"]) == {"mae", "r2"}, "the test section and the baseline both need exactly mae and r2 for a regression."
    assert rep["cv_dev"]["metric"] == "neg_mean_absolute_error" and set(rep["cv_dev"]) == {"metric", "mean", "std"}, "cv_dev must hold the metric name (neg_mean_absolute_error), the mean and the std of the folds."
    json.dumps(rep)  # everything must be JSON-friendly


def test_cv_matches_a_manual_run_on_the_dev_part_only(table, reg_cfg):
    from sklearn.model_selection import KFold, cross_val_score
    model, rep = trained_reg(table, reg_cfg)
    dev, test = train_test_split(table, test_size=0.2, random_state=3)
    scores = cross_val_score(build_pipeline(reg_cfg), dev[reg_cfg.features], dev["price_lakh"], cv=KFold(5, shuffle=True, random_state=3), scoring="neg_mean_absolute_error")
    assert rep["cv_dev"]["mean"] == pytest.approx(scores.mean(), rel=1e-9), "cv_dev.mean: 5-fold KFold(shuffle=True, random_state=seed) on the DEV rows only, scoring neg_mean_absolute_error."
    assert rep["cv_dev"]["std"] == pytest.approx(scores.std(ddof=1), rel=1e-9), "cv_dev.std uses ddof=1."


def test_baseline_is_the_dev_mean_and_the_model_beats_it(table, reg_cfg):
    model, rep = trained_reg(table, reg_cfg)
    dev, test = train_test_split(table, test_size=0.2, random_state=3)
    want = float(np.mean(np.abs(test["price_lakh"] - dev["price_lakh"].mean())))
    assert rep["test_baseline"]["mae"] == pytest.approx(want, rel=1e-9), "the baseline predicts the mean price of the DEV rows (DummyRegressor in the same pipeline)."
    assert rep["test"]["mae"] < 0.3 * rep["test_baseline"]["mae"], "the model must beat the mean baseline clearly on this data."
    assert rep["test"]["r2"] > 0.85, "the model must reach r2 above 0.85 on the held-out rows."


def test_the_sealed_test_rows_do_not_influence_the_model(table, reg_cfg):
    model, rep = trained_reg(table, reg_cfg)
    dev, test = train_test_split(table, test_size=0.2, random_state=3)
    broken = table.copy()
    rng = np.random.default_rng(0)
    broken.loc[test.index, "price_lakh"] = rng.permutation(test["price_lakh"].to_numpy())
    model2, rep2 = cached("reg_broken", lambda: train(reg_cfg, broken))
    probe = dev[reg_cfg.features].head(25)
    np.testing.assert_allclose(model2.predict(probe), model.predict(probe), rtol=1e-9, err_msg="shuffling the TARGETS of the test rows changed the fitted model: the test rows leaked into fitting or cross-validation.")
    assert rep2["cv_dev"]["mean"] == pytest.approx(rep["cv_dev"]["mean"], rel=1e-9), "the cross-validation score must not depend on the test rows."
    assert rep2["test"]["mae"] > 2 * rep["test"]["mae"], "with shuffled test targets the test score must get much worse (it is computed on those rows)."


def test_same_seed_same_report(table, reg_cfg):
    _, rep = trained_reg(table, reg_cfg)
    _, again = cached("reg_again", lambda: train(reg_cfg, table))
    assert rep["cv_dev"] == again["cv_dev"] and rep["test"] == again["test"] and rep["data"] == again["data"], "two runs with the same config and data must give identical numbers (seed everything)."


def test_missing_columns_are_named(table, reg_cfg):
    with pytest.raises(ValueError, match="columns not in the data") as e:
        train(reg_cfg, table.drop(columns=["mileage_km", "city"]))
    assert "mileage_km" in str(e.value) and "city" in str(e.value), "the message must name the missing columns."


def test_classification_run(clf_table, clf_cfg):
    model, rep = trained_clf(clf_table, clf_cfg)
    assert set(rep["test"]) == {"auc", "average_precision", "brier"} and rep["cv_dev"]["metric"] == "roc_auc", "a classification report needs auc, average_precision and brier on the test rows, and the cv metric roc_auc."
    assert rep["test_baseline"]["auc"] == pytest.approx(0.5), "the prior baseline has AUC 0.5."
    assert rep["test"]["auc"] > 0.8, f"the ask ratio is a strong signal: test AUC {rep['test']['auc']:.3f} should be above 0.8."
    assert rep["cv_dev"]["mean"] > 0.8, "the cross-validated AUC on the dev rows must be above 0.8 too."
    dev, test = train_test_split(clf_table, test_size=0.2, random_state=5, stratify=clf_table["sold_30d"])
    assert rep["data"]["train_rows"] == len(dev) and rep["data"]["test_rows"] == len(test), "the split must be stratified on the target with random_state equal to the seed, so the row counts match."


# ---------------------------------------------------------------- save and serve
def test_save_files_and_predictor_round_trip(table, reg_cfg, tmp_path):
    model, rep = trained_reg(table, reg_cfg)
    folder = tmp_path / "artefact"
    save(model, rep, folder)
    assert (folder / "model.joblib").exists() and (folder / "report.json").exists(), "save creates the folder with model.joblib and report.json."
    assert json.loads((folder / "report.json").read_text(encoding="utf-8")) == rep, "report.json must hold the report."
    p = Predictor(folder)
    X = table.head(40)
    np.testing.assert_allclose(p.predict(X), model.predict(X[reg_cfg.features]), rtol=1e-12, err_msg="the Predictor must reproduce the model's predictions.")
    shuffled = X[list(X.columns[::-1])].assign(extra=1)
    np.testing.assert_allclose(p.predict(shuffled), p.predict(X), rtol=1e-12, err_msg="reordered and extra columns must not change the result: select cfg.features by name.")
    one = p.predict_one(X.iloc[0].to_dict())
    assert isinstance(one, float) and one == pytest.approx(float(model.predict(X.head(1)[reg_cfg.features])[0])), "predict_one must return a plain float equal to the model prediction for that row."


def test_predictor_rejects_bad_input_and_a_different_version(table, reg_cfg, tmp_path):
    model, rep = trained_reg(table, reg_cfg)
    folder = tmp_path / "a"
    save(model, rep, folder)
    p = Predictor(folder)
    with pytest.raises(ValueError, match="missing input columns") as e:
        p.predict(table.head(3).drop(columns=["year"]))
    assert "year" in str(e.value), "name the missing column in the message."
    bad = copy.deepcopy(rep)
    bad["environment"]["sklearn"] = "0.0.1"
    folder2 = tmp_path / "b"
    save(model, bad, folder2)
    with pytest.raises(RuntimeError):
        Predictor(folder2)


def test_a_fresh_process_predicts_the_same_numbers(table, reg_cfg, tmp_path):
    model, rep = trained_reg(table, reg_cfg)
    folder = tmp_path / "fresh"
    save(model, rep, folder)
    X = table.head(10)
    code = (
        "import json, sys, pandas as pd\n"
        "from solution import Predictor\n"
        "p = Predictor(sys.argv[1])\n"
        "rows = pd.DataFrame(json.loads(sys.argv[2]))\n"
        "print(json.dumps([float(v) for v in p.predict(rows)]))\n"
    )
    env = dict(os.environ, PYTHONPATH=str(HERE) + os.pathsep + os.environ.get("PYTHONPATH", ""))
    res = subprocess.run([sys.executable, "-c", code, str(folder), X.to_json(orient="records")], capture_output=True, text=True, cwd=str(HERE), env=env, timeout=180)
    assert res.returncode == 0, f"the fresh process failed: {res.stderr[-500:]}"
    np.testing.assert_allclose(json.loads(res.stdout), model.predict(X[reg_cfg.features]), rtol=1e-9, err_msg="a new process must give the same predictions from the saved folder.")


def test_classification_predictor_gives_probabilities(clf_table, clf_cfg, tmp_path):
    model, rep = trained_clf(clf_table, clf_cfg)
    save(model, rep, tmp_path / "c")
    p = Predictor(tmp_path / "c")
    got = p.predict(clf_table.head(20))
    assert ((got >= 0) & (got <= 1)).all(), "classification: predict returns the probability of class 1."
    np.testing.assert_allclose(got, model.predict_proba(clf_table.head(20)[clf_cfg.features])[:, 1], rtol=1e-12)
