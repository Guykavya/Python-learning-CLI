import math

import numpy as np
import pytest

from conftest import MLP, two_circles
from solution import diagnose

CHECKS = ["initial_loss_ok", "grads_nonzero", "update_ratio_ok", "overfits_small_batch", "beats_baseline"]
LR = 0.3


def healthy(seed):
    return MLP([2, 32, 32, 2], act="tanh", init="xavier", seed=seed)


def test_report_has_every_key():
    X, y = two_circles(300, 0)
    rep = diagnose(healthy(0), X, y, LR)
    for key in ["initial_loss", "update_ratio", "small_batch_loss", "holdout_acc", "baseline_acc", "problems"] + CHECKS:
        assert key in rep, f"the report needs the key {key!r}."
    for key in CHECKS:
        assert rep[key] in (True, False), f"{key!r} must be True or False."
    assert rep["problems"] == [k for k in CHECKS if not rep[k]], (
        "'problems' lists the names of the checks that are False, in the order of the statement.")
    assert rep["initial_loss"] == pytest.approx(healthy(0).loss(X, y)), "initial_loss is net.loss(X, y) before any training."


def test_the_callers_network_is_not_changed():
    X, y = two_circles(300, 0)
    net = healthy(0)
    before = [p.copy() for p in net.params()]
    diagnose(net, X, y, LR)
    assert all(np.array_equal(p, q) for p, q in zip(net.params(), before)), (
        "diagnose trained the caller's network. Train copies (copy.deepcopy(net)) for the overfit and hold-out checks.")


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_a_healthy_network_passes_everything(seed):
    X, y = two_circles(300, seed)
    rep = diagnose(healthy(seed), X, y, LR)
    assert rep["problems"] == [], (
        f"a healthy tanh network with lr 0.3 should pass every check, but failed {rep['problems']}. "
        f"(initial loss {rep['initial_loss']:.3f}, update ratio {rep['update_ratio']:.2e}, "
        f"loss on 20 examples {rep['small_batch_loss']:.4f}, hold-out accuracy {rep['holdout_acc']:.3f}). "
        "Check the thresholds, the step counts (1000 and 300) and that the ratio uses weight MATRICES only.")


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_learning_rate_ten_is_flagged(seed):
    X, y = two_circles(300, seed)
    rep = diagnose(healthy(seed), X, y, 10.0)
    assert not rep["update_ratio_ok"], (
        f"with lr = 10 one step changes the weights by {rep['update_ratio']:.2g} of their size; the check must fail above 0.1. "
        "ratio = lr * norm(dW) / norm(W), the largest over the weight matrices.")


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_shuffled_labels_pass_the_cheap_checks_but_do_not_generalise(seed):
    X, y = two_circles(300, seed)
    y_bad = np.random.default_rng(seed + 10).permutation(y)
    rep = diagnose(healthy(seed), X, y_bad, LR)
    assert rep["initial_loss_ok"] and rep["grads_nonzero"] and rep["update_ratio_ok"], (
        "with shuffled labels the network itself is fine: the first three checks should pass.")
    assert not rep["beats_baseline"], (
        f"with shuffled labels the hold-out accuracy ({rep['holdout_acc']:.3f}) should not beat the majority baseline "
        f"({rep['baseline_acc']:.3f}) by 0.1. Train on the first 70% only and measure on the rest.")


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_zero_initialisation_is_flagged(seed):
    X, y = two_circles(300, seed)
    rep = diagnose(MLP([2, 32, 32, 2], act="relu", init="zero", seed=seed), X, y, LR)
    assert not rep["grads_nonzero"], (
        "with all weights zero the weight gradients are exactly zero: grads_nonzero must be False when ANY gradient array "
        "is all zeros (largest absolute value <= 1e-12).")


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_no_non_linearity_cannot_overfit(seed):
    X, y = two_circles(300, seed)
    rep = diagnose(MLP([2, 32, 32, 2], act="identity", seed=seed), X, y, LR)
    assert rep["grads_nonzero"] and rep["update_ratio_ok"], "a linear network gets healthy gradients; those checks should pass."
    assert not rep["overfits_small_batch"], (
        f"a network without a non-linearity is a linear model and cannot separate a circle from a ring, even on 20 points; "
        f"its loss stayed at {rep['small_batch_loss']:.3f}. The check: loss after 1000 SGD steps on X[:20] below 0.1.")


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_huge_logits_fail_the_initial_loss_check(seed):
    X, y = two_circles(300, seed)
    net = healthy(seed)
    net.W[-1] *= 100
    rep = diagnose(net, X, y, LR)
    assert not rep["initial_loss_ok"], (
        f"initial loss {rep['initial_loss']:.2f} is far from ln 2 = {math.log(2):.3f}; the check must fail when "
        "|initial loss - ln C| >= 0.5.")
