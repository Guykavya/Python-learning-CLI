import numpy as np
import pytest

from conftest import BatchNorm1d, Linear, Sequential, Tanh, build, warm_up
from solution import load_state, save_state

X = np.random.default_rng(42).normal(2.0, 3.0, (20, 6))


def test_round_trip_gives_identical_predictions(tmp_path):
    a = build(seed=0)
    warm_up(a, seed=1)
    path = tmp_path / "model.npz"
    save_state(a, path)
    assert path.exists(), "save_state must write the file at `path` (np.savez(path, ...))."
    b = build(seed=7)
    load_state(b, path)
    assert np.array_equal(a.forward(X, train=False), b.forward(X, train=False)), (
        "after loading, the outputs must be identical. Did you save the batch-norm running statistics too? Every array "
        "of every layer's state() must be saved, not just W and b.")
    assert np.array_equal(a.predict(X), b.predict(X)), "the predictions must be identical after loading."


def test_file_layout(tmp_path):
    a = build(seed=0)
    path = tmp_path / "model.npz"
    save_state(a, path)
    with np.load(path) as data:
        keys = sorted(data.files)
        w = data["layer3_0"]
    expected = sorted(["layer0_0", "layer0_1", "layer1_0", "layer1_1", "layer1_2", "layer1_3", "layer3_0", "layer3_1"])
    assert keys == expected, (
        f"the file should hold the keys {expected}, got {keys}. Name each array layer{{i}}_{{j}}: i = position of the layer "
        "in net.layers, j = position in that layer's state(). Tanh has no state, so there is no layer2_*.")
    assert np.array_equal(w, a.layers[3].W), "layer3_0 must be the weight matrix of layer 3."


def test_load_updates_the_arrays_in_place(tmp_path):
    a = build(seed=0)
    save_state(a, tmp_path / "m.npz")
    b = build(seed=7)
    W_obj = b.layers[0].W
    load_state(b, tmp_path / "m.npz")
    assert b.layers[0].W is W_obj, (
        "load_state replaced the array object. An optimiser holds references to the parameter arrays, so copy INTO them: "
        "arr[...] = saved.")
    assert np.array_equal(W_obj, a.layers[0].W), "the values were not copied into the existing array."


def test_wrong_shape_names_the_layer(tmp_path):
    save_state(build(seed=0), tmp_path / "m.npz")
    rng = np.random.default_rng(0)
    other = Sequential(Linear(6, 8, rng), BatchNorm1d(8), Tanh(), Linear(8, 5, rng))       # 5 outputs instead of 3
    with pytest.raises(ValueError) as info:
        load_state(other, tmp_path / "m.npz")
    message = str(info.value)
    assert "layer 3" in message and "Linear" in message, (
        f"the error should name the layer, like 'layer 3 (Linear): ...'; got {message!r}.")


def test_failed_load_changes_nothing(tmp_path):
    save_state(build(seed=0), tmp_path / "m.npz")
    rng = np.random.default_rng(5)                         # different weights from the saved network
    other = Sequential(Linear(6, 8, rng), BatchNorm1d(8), Tanh(), Linear(8, 5, rng))
    before = [arr.copy() for layer in other.layers for arr in layer.state()]
    with pytest.raises(ValueError):
        load_state(other, tmp_path / "m.npz")
    after = [arr for layer in other.layers for arr in layer.state()]
    assert all(np.array_equal(x, y) for x, y in zip(before, after)), (
        "the load failed at layer 3 but layers 0 and 1 had already been overwritten. Check every key and shape first, "
        "and copy only when all of them are fine.")


def test_missing_or_extra_arrays_raise(tmp_path):
    rng = np.random.default_rng(0)
    small = Sequential(Linear(6, 8, rng), Tanh(), Linear(8, 3, rng))
    save_state(small, tmp_path / "small.npz")
    with pytest.raises(ValueError):
        load_state(build(seed=0), tmp_path / "small.npz")          # the batch-norm layer finds nothing to load
    save_state(build(seed=0), tmp_path / "big.npz")
    rng = np.random.default_rng(1)
    shorter = Sequential(Linear(6, 8, rng), BatchNorm1d(8))
    with pytest.raises(ValueError):
        load_state(shorter, tmp_path / "big.npz")                  # the file has layers the network does not
