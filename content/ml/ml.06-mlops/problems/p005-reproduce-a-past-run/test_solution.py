import json
import shutil

import pytest

from conftest import file_sha256, run_experiment
from solution import reproduce


def test_same_data_gives_identical_metrics(tracked):
    root, data_file, _ = tracked
    for run_id in ("run001", "run002"):
        out = reproduce(root, run_id, data_file, run_experiment)
        assert set(out) == {"auc", "accuracy"}, f"Return one entry per recorded metric; got {sorted(out)}."
        for name, (recorded, new, same) in out.items():
            assert recorded == new and same is True, f"{run_id} {name}: recorded {recorded!r} but the refit gave {new!r}. Pass the stored params to run_experiment unchanged."


def test_return_values_are_the_recorded_and_the_new_number(tracked):
    root, data_file, _ = tracked
    rec = json.loads((root / "run001" / "run.json").read_text(encoding="utf-8"))
    out = reproduce(root, "run001", data_file, run_experiment)
    assert out["auc"][0] == rec["metrics"]["auc"], "The first number in each tuple is the RECORDED metric."
    assert out["auc"][1] == run_experiment(rec["params"], data_file)[1]["auc"], "The second number is the metric of the refit."


def test_a_copy_of_the_data_in_another_place_is_the_same_data(tracked, tmp_path):
    root, data_file, _ = tracked
    elsewhere = tmp_path / "other" / "copy.csv"
    elsewhere.parent.mkdir()
    shutil.copy(data_file, elsewhere)
    out = reproduce(root, "run001", elsewhere, run_experiment)
    assert all(same for _, _, same in out.values()), "The hash decides whether the data is the same, not the file name or location."


def test_changed_data_raises_value_error_naming_both_hashes(tracked, tmp_path):
    root, data_file, _ = tracked
    changed = tmp_path / "changed.csv"
    changed.write_bytes(data_file.read_bytes().replace(b"basic", b"Basic", 1))
    called = []

    def spy(params, path):
        called.append(path)
        return run_experiment(params, path)

    with pytest.raises(ValueError) as err:
        reproduce(root, "run001", changed, spy)
    msg = str(err.value)
    recorded = json.loads((root / "run001" / "run.json").read_text(encoding="utf-8"))["data"]["sha256"]
    assert recorded in msg and file_sha256(changed) in msg, f"The message must contain the recorded hash {recorded} and the current hash {file_sha256(changed)}; got: {msg}"
    assert not called, "Do not retrain when the data changed: check the hash first, then call run_experiment."


def test_a_tampered_metric_is_reported_as_not_the_same(tracked):
    root, data_file, _ = tracked
    path = root / "run001" / "run.json"
    rec = json.loads(path.read_text(encoding="utf-8"))
    rec["metrics"]["auc"] += 0.01
    path.write_text(json.dumps(rec), encoding="utf-8")
    out = reproduce(root, "run001", data_file, run_experiment)
    assert out["auc"][2] is False, "same must be recorded == new, compared exactly; the edited auc must give False."
    assert out["accuracy"][2] is True, "The untouched metric is still the same."
