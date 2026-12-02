import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

from solution import predict_one, save

HERE = Path(__file__).resolve().parent


def record(X, i=0):
    row = X.iloc[i].to_dict()
    return {k: (v.item() if hasattr(v, "item") else v) for k, v in row.items()}


def test_round_trip_in_one_process(fitted, tmp_path):
    pipe, X, y = fitted
    path = tmp_path / "m.joblib"
    save(pipe, path)
    assert path.exists() and path.stat().st_size > 0, "save must write the file at the given path."
    got = predict_one(path, record(X, 0))
    assert isinstance(got, float), "return a plain Python float, not a NumPy array or scalar."
    np.testing.assert_allclose(got, pipe.predict(X.iloc[[0]])[0], rtol=1e-12, err_msg="the loaded model must predict exactly what the original predicts.")


def test_a_fresh_process_gives_the_same_number(fitted, tmp_path):
    pipe, X, y = fitted
    path = tmp_path / "m.joblib"
    save(pipe, path)
    rec = record(X, 3)
    code = "import json, sys; from solution import predict_one; print(json.dumps(predict_one(sys.argv[1], json.loads(sys.argv[2]))))"
    env = dict(os.environ, PYTHONPATH=str(HERE) + os.pathsep + os.environ.get("PYTHONPATH", ""))
    res = subprocess.run([sys.executable, "-c", code, str(path), json.dumps(rec)], capture_output=True, text=True, cwd=str(HERE), env=env, timeout=120)
    assert res.returncode == 0, f"the fresh process failed: {res.stderr[-400:]}"
    np.testing.assert_allclose(json.loads(res.stdout), pipe.predict(X.iloc[[3]])[0], rtol=1e-12, err_msg="a new process must give the same prediction (save the WHOLE pipeline, not only the model).")


def test_an_unseen_category_still_predicts(fitted, tmp_path):
    pipe, X, y = fitted
    path = tmp_path / "m.joblib"
    save(pipe, path)
    rec = record(X, 1)
    rec["brand"] = "Tesla"
    assert np.isfinite(predict_one(path, rec)), "the pipeline handles unknown categories; do not pre-process the record yourself."
