import pytest

from solution import stages_to_run

# A four-stage pipeline written in the WRONG order on purpose (the data flow is prepare -> features -> train -> evaluate).
STAGES = {
    "evaluate": {"deps": ["model.pkl", "holdout.csv"], "outs": ["metrics.json"]},
    "train": {"deps": ["features.csv", "train.py"], "outs": ["model.pkl"]},
    "features": {"deps": ["clean.csv", "features.py"], "outs": ["features.csv"]},
    "prepare": {"deps": ["raw.csv", "prepare.py"], "outs": ["clean.csv"]},
}
LOCK = {p: f"h-{p}" for p in ["raw.csv", "prepare.py", "clean.csv", "features.py", "features.csv", "train.py", "model.pkl",
                              "holdout.csv", "metrics.json"]}


def plan(**changed):
    now = dict(LOCK)
    for path, value in changed.items():
        key = path.replace("_", ".")
        if value is None:
            now.pop(key)
        else:
            now[key] = value
    return stages_to_run(STAGES, now, LOCK)


def test_nothing_changed_means_nothing_to_run():
    assert stages_to_run(STAGES, dict(LOCK), LOCK) == [], "If every hash equals the lock, no stage is stale."


def test_the_first_stage_input_changed_runs_everything_in_data_flow_order():
    assert plan(raw_csv="new") == ["prepare", "features", "train", "evaluate"], \
        "raw.csv feeds prepare; prepare's output feeds features, and so on. Order by data flow, not by the order written in the dict."


def test_a_change_in_the_middle_reruns_only_downstream():
    assert plan(train_py="new") == ["train", "evaluate"], "Upstream stages (prepare, features) did not change and must not rerun."


def test_a_changed_side_input_of_the_last_stage():
    assert plan(holdout_csv="new") == ["evaluate"], "Only evaluate depends on holdout.csv; nothing downstream of it."


def test_a_missing_file_counts_as_changed():
    assert plan(model_pkl=None) == ["train", "evaluate"], \
        "model.pkl is an OUT of train and a dep of evaluate and is missing now: both are stale (a missing path is a changed path)."


def test_a_path_missing_from_the_lock_counts_as_changed():
    lock = {k: v for k, v in LOCK.items() if k != "features.py"}
    got = stages_to_run(STAGES, dict(LOCK), lock)
    assert got == ["features", "train", "evaluate"], "features.py is not in the lock: first run of that stage, so it and everything after it must run."


def test_a_hand_edited_output_makes_its_producer_stale_too():
    assert plan(features_csv="edited") == ["features", "train", "evaluate"], \
        "features.csv is an OUT of features (so features is stale) and a DEP of train (so train, and evaluate after it, are stale)."


def test_independent_branches_keep_the_written_order():
    stages = {
        "b": {"deps": ["b.in"], "outs": ["b.out"]},
        "a": {"deps": ["a.in"], "outs": ["a.out"]},
        "join": {"deps": ["a.out", "b.out"], "outs": ["j"]},
        "c": {"deps": ["c.in"], "outs": ["c.out"]},
    }
    lock = {p: "1" for p in ["a.in", "b.in", "c.in", "a.out", "b.out", "c.out", "j"]}
    now = {**lock, "a.in": "2", "b.in": "2", "c.in": "2"}
    assert stages_to_run(stages, now, lock) == ["b", "a", "join", "c"], \
        "Written order b, a, join, c. b and a are ready first; after them 'join' (written before c) is ready together with c, so join goes first."


def test_a_diamond():
    stages = {
        "top": {"deps": ["src"], "outs": ["t"]},
        "left": {"deps": ["t"], "outs": ["l"]},
        "right": {"deps": ["t"], "outs": ["r"]},
        "bottom": {"deps": ["l", "r"], "outs": ["out"]},
    }
    lock = {p: "1" for p in ["src", "t", "l", "r", "out"]}
    assert stages_to_run(stages, {**lock, "r": "x"}, lock) == ["right", "bottom"], "A changed 'r' makes right (its out) and bottom (its dep) stale, not left."
    assert stages_to_run(stages, {**lock, "src": "x"}, lock) == ["top", "left", "right", "bottom"], "Everything below a changed source reruns, each stage once."


def test_external_files_are_not_stages():
    stages = {"only": {"deps": ["data.csv", "params.yaml"], "outs": ["model"]}}
    lock = {"data.csv": "1", "params.yaml": "1", "model": "1"}
    assert stages_to_run(stages, {**lock, "params.yaml": "2"}, lock) == ["only"], "A dep that no stage produces is an external file; its hash is compared with the lock."


def test_a_cycle_raises_and_names_a_stage_on_it():
    stages = {
        "clean": {"deps": ["raw"], "outs": ["c"]},
        "fit": {"deps": ["c", "g"], "outs": ["m"]},
        "features": {"deps": ["m"], "outs": ["g"]},
    }
    lock = {p: "1" for p in ["raw", "c", "g", "m"]}
    with pytest.raises(ValueError) as err:
        stages_to_run(stages, dict(lock), lock)
    msg = str(err.value)
    assert "fit" in msg or "features" in msg, f"The message must name a stage on the cycle (fit -> features -> fit); got: {msg}"


def test_a_stage_that_depends_on_itself_is_a_cycle():
    stages = {"loop": {"deps": ["x"], "outs": ["x"]}}
    with pytest.raises(ValueError, match="loop"):
        stages_to_run(stages, {"x": "1"}, {"x": "1"})


def test_does_not_modify_its_inputs():
    now, lock = dict(LOCK, **{"raw.csv": "new"}), dict(LOCK)
    snapshot = ({k: dict(deps=list(v["deps"]), outs=list(v["outs"])) for k, v in STAGES.items()}, dict(now), dict(lock))
    stages_to_run(STAGES, now, lock)
    assert ({k: dict(deps=list(v["deps"]), outs=list(v["outs"])) for k, v in STAGES.items()}, now, lock) == snapshot, "Plan without changing the dicts you were given."
