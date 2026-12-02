import math

import numpy as np
import pytest
from sklearn.datasets import make_moons

from conftest import MLP, Spy
from solution import train


def moons(seed):
    X, y = make_moons(n_samples=500, noise=0.2, random_state=seed)
    return X[:300], y[:300], X[300:], y[300:]


def test_history_has_one_entry_per_epoch():
    Xt, yt, Xv, yv = moons(0)
    h = train(MLP([2, 8, 2], seed=0), Xt, yt, Xv, yv, epochs=5)
    assert isinstance(h, list) and len(h) == 5, "train must return a list with one dict per epoch (epochs=5 gives 5 entries)."
    assert [e["epoch"] for e in h] == [1, 2, 3, 4, 5], "number the epochs from 1, not from 0."
    for key in ["train_loss", "val_loss", "train_acc", "val_acc"]:
        assert key in h[0], f"every history entry needs the key {key!r}."
        assert isinstance(h[0][key], float), f"{key!r} should be a plain float (wrap NumPy values in float())."
    assert 0.0 <= h[-1]["val_acc"] <= 1.0, "accuracy is a share between 0 and 1, not a count."


def test_parameters_are_updated_in_place():
    Xt, yt, Xv, yv = moons(0)
    net = MLP([2, 8, 2], seed=0)
    originals = net.params()
    before = [p.copy() for p in originals]
    train(net, Xt, yt, Xv, yv, epochs=2)
    assert all(a is b for a, b in zip(net.params(), originals)), "do not replace the network's arrays; update them in place."
    assert any(not np.array_equal(p, q) for p, q in zip(originals, before)), (
        "the weights did not change. `p = p - lr * g` only rebinds a local name; write `p -= lr * g` so the "
        "network's own arrays change.")


def test_every_example_once_per_epoch_in_batches():
    Xt, yt, Xv, yv = moons(0)
    spy = Spy(MLP([2, 8, 2], seed=0))
    train(spy, Xt, yt, Xv, yv, epochs=3, batch=32)
    sizes = [len(b) for b in spy.batches]
    assert len(sizes) == 3 * math.ceil(300 / 32), (
        f"expected {math.ceil(300 / 32)} mini-batches per epoch (the last one smaller), got {len(sizes)} in 3 epochs. "
        "Step through range(0, N, batch).")
    assert max(sizes) == 32, "no mini-batch may be larger than `batch`."
    per_epoch = len(sizes) // 3
    for e in range(3):
        rows = np.vstack(spy.batches[e * per_epoch:(e + 1) * per_epoch])
        assert len(rows) == 300, "each epoch must use every training example exactly once."
        assert np.array_equal(np.sort(rows[:, 0]), np.sort(Xt[:, 0])), (
            "the rows in one epoch are not exactly the training rows: use a permutation of the indices, "
            "not random choices with repetition.")


def test_shuffles_every_epoch_and_never_trains_on_validation():
    Xt, yt, Xv, yv = moons(0)
    spy = Spy(MLP([2, 8, 2], seed=0))
    train(spy, Xt, yt, Xv, yv, epochs=3, batch=32)
    per_epoch = len(spy.batches) // 3
    first = [spy.batches[e * per_epoch] for e in range(3)]
    assert not np.array_equal(first[0], first[1]) and not np.array_equal(first[1], first[2]), (
        "the first mini-batch is the same in every epoch: draw a NEW permutation at the start of each epoch.")
    assert not np.array_equal(first[0], Xt[:32]), "the data are used in their original order: shuffle before cutting batches."
    val_rows = {tuple(r) for r in Xv}
    seen = {tuple(r) for b in spy.batches for r in b}
    assert not (seen & val_rows), "validation rows reached loss_and_grads: the validation set is for measuring only."


def test_the_seed_makes_runs_repeatable():
    Xt, yt, Xv, yv = moons(1)
    h1 = train(MLP([2, 8, 2], seed=0), Xt, yt, Xv, yv, epochs=3, seed=5)
    h2 = train(MLP([2, 8, 2], seed=0), Xt, yt, Xv, yv, epochs=3, seed=5)
    h3 = train(MLP([2, 8, 2], seed=0), Xt, yt, Xv, yv, epochs=3, seed=6)
    assert h1 == h2, "two runs with the same seed must give the same history: make the generator from `seed`."
    assert h1 != h3, "a different seed should shuffle differently: use np.random.default_rng(seed), not a fixed seed."


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_learns_the_moons(seed):
    Xt, yt, Xv, yv = moons(seed)
    net = MLP([2, 16, 16, 2], seed=seed)
    loss0 = net.loss(Xt, yt)
    h = train(net, Xt, yt, Xv, yv)                          # the defaults: epochs=100, batch=32, lr=0.1
    assert len(h) == 100, "with the default epochs=100 the history must have 100 entries."
    assert h[19]["train_loss"] < h[0]["train_loss"] and h[19]["train_loss"] < 0.7 * loss0, (
        "the training loss did not fall clearly within 20 epochs. Check the sign of the update (p -= lr * g) "
        "and that you call loss_and_grads on the mini-batch, not on the whole set once.")
    baseline = max(np.mean(yv), 1 - np.mean(yv))
    assert h[-1]["val_acc"] > baseline + 0.2, "the network is not much better than always guessing the majority class."
    assert h[-1]["val_acc"] >= 0.90, (
        f"validation accuracy {h[-1]['val_acc']:.3f} is below 0.90 (the reference reaches 0.95-0.98). "
        "Check the default learning rate and epochs, and that every batch is a real mini-batch.")
