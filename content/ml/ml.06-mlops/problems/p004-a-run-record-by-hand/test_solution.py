import datetime as dt
import hashlib
import json
import platform

import numpy as np
import pytest

from solution import tracked_run


@pytest.fixture
def data_file(tmp_path):
    p = tmp_path / "customers.csv"
    p.write_bytes(b"a,b\n1,2\n3,4\n")
    return p


def load(root, run_id):
    return json.loads((root / run_id / "run.json").read_text(encoding="utf-8"))


def test_creates_a_numbered_folder_and_run_json(tmp_path, data_file):
    root = tmp_path / "runs" / "deeper"          # does not exist yet
    with tracked_run(root, "baseline", {"C": 1.0, "seed": 0}, data_file) as run:
        run.log_metric("auc", 0.69)
    assert (root / "run001" / "run.json").exists(), "Create root (with parents) and write root/run001/run.json."
    rec = load(root, "run001")
    assert rec["run_id"] == "run001" and rec["name"] == "baseline", "The record needs run_id and name."
    assert rec["params"] == {"C": 1.0, "seed": 0}, "params must be stored exactly as given."
    assert rec["metrics"] == {"auc": 0.69}, "metrics must hold what log_metric stored."
    assert rec["artifacts"] == [], "artifacts starts as an empty list."


def test_second_run_gets_a_new_folder(tmp_path, data_file):
    root = tmp_path / "runs"
    for expected in ("run001", "run002", "run003"):
        with tracked_run(root, "x", {}, data_file) as run:
            assert run.folder == root / expected, f"Run folders are numbered by the entries already in root; expected {expected}, got {run.folder.name}."
    assert sorted(p.name for p in root.iterdir()) == ["run001", "run002", "run003"], "Two runs must never share a folder."


def test_the_data_hash_and_environment_are_recorded(tmp_path, data_file):
    with tracked_run(tmp_path / "r", "x", {}, data_file):
        pass
    rec = load(tmp_path / "r", "run001")
    assert rec["data"]["sha256"] == hashlib.sha256(data_file.read_bytes()).hexdigest()[:16], "data.sha256 is the first 16 hex characters of the SHA-256 of the data file."
    assert rec["data"]["file"] == str(data_file), "data.file is str(data_file)."
    assert rec["env"]["python"] == platform.python_version(), "env.python is platform.python_version()."


def test_started_is_an_utc_iso_time_and_seconds_a_number(tmp_path, data_file):
    with tracked_run(tmp_path / "r", "x", {}, data_file):
        pass
    rec = load(tmp_path / "r", "run001")
    started = dt.datetime.fromisoformat(rec["started"])
    assert started.utcoffset() == dt.timedelta(0), "started must be a timezone-aware UTC time (datetime.now(timezone.utc).isoformat())."
    assert isinstance(rec["seconds"], (int, float)) and rec["seconds"] >= 0, "seconds is the wall time of the body, a non-negative number."
    assert rec["status"] == "FINISHED", "A run that ends normally has status FINISHED."


def test_log_metric_converts_to_float(tmp_path, data_file):
    with tracked_run(tmp_path / "r", "x", {}, data_file) as run:
        run.log_metric("auc", np.float32(0.5))
        run.log_metric("n", 3)
    rec = load(tmp_path / "r", "run001")
    assert rec["metrics"] == {"auc": 0.5, "n": 3.0}, "Store float(value): a NumPy scalar cannot always be written to JSON."
    assert isinstance(rec["metrics"]["n"], float), "Metrics are floats, so n=3 is stored as 3.0."


def test_log_artifact_copies_the_file(tmp_path, data_file):
    model = tmp_path / "model.bin"
    model.write_bytes(b"\x00\x01\x02")
    with tracked_run(tmp_path / "r", "x", {}, data_file) as run:
        run.log_artifact(model)
    assert (tmp_path / "r" / "run001" / "model.bin").read_bytes() == b"\x00\x01\x02", "Copy the file into the run folder (shutil.copy)."
    assert load(tmp_path / "r", "run001")["artifacts"] == ["model.bin"], "Record the file NAME (not the full path) in artifacts."


def test_a_failing_run_is_recorded_and_the_error_goes_on(tmp_path, data_file):
    root = tmp_path / "r"
    with pytest.raises(ValueError, match="boom"):
        with tracked_run(root, "bad", {"C": 2}, data_file) as run:
            run.log_metric("auc", 0.5)
            raise ValueError("boom")
    rec = load(root, "run001")
    assert rec["status"] == "FAILED: boom", f"A failing body must give status 'FAILED: <message>' and still write run.json; got {rec.get('status')!r}."
    assert rec["metrics"] == {"auc": 0.5}, "Metrics logged before the failure are kept."
    assert "seconds" in rec, "seconds is recorded also when the run fails (use finally)."
