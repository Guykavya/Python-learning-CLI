import copy
import math

import numpy as np


def _sgd(net, X, y, lr, steps):
    params = net.params()
    for _ in range(steps):
        _, grads = net.loss_and_grads(X, y)
        for p, g in zip(params, grads):
            p -= lr * g


def diagnose(net, X, y, lr, n_classes=2):
    rep = {}
    # 1. the initial loss should be near ln C
    rep["initial_loss"] = net.loss(X, y)
    rep["initial_loss_ok"] = abs(rep["initial_loss"] - math.log(n_classes)) < 0.5
    # 2. every parameter receives some gradient
    _, grads = net.loss_and_grads(X, y)
    rep["grads_nonzero"] = all(float(np.max(np.abs(g))) > 1e-12 for g in grads)
    # 3. size of one update compared with the weights, worst weight matrix
    ratios = [lr * np.linalg.norm(g) / max(np.linalg.norm(p), 1e-12)
              for p, g in zip(net.params(), grads) if p.ndim == 2]
    rep["update_ratio"] = float(max(ratios))
    rep["update_ratio_ok"] = 1e-5 <= rep["update_ratio"] <= 0.1
    # 4. can it memorise 20 examples? (on a copy: the caller's network is not touched)
    small = copy.deepcopy(net)
    with np.errstate(all="ignore"):
        _sgd(small, X[:20], y[:20], lr, 1000)
        rep["small_batch_loss"] = small.loss(X[:20], y[:20])
    rep["overfits_small_batch"] = bool(np.isfinite(rep["small_batch_loss"]) and rep["small_batch_loss"] < 0.1)
    # 5. does it learn something that generalises? first 70% to train, the rest held out
    k = int(0.7 * len(y))
    full = copy.deepcopy(net)
    with np.errstate(all="ignore"):
        _sgd(full, X[:k], y[:k], lr, 300)
        rep["holdout_acc"] = float(np.mean(full.predict(X[k:]) == y[k:]))
    rep["baseline_acc"] = float(np.max(np.bincount(y[k:], minlength=n_classes)) / len(y[k:]))
    rep["beats_baseline"] = rep["holdout_acc"] >= rep["baseline_acc"] + 0.1
    rep["problems"] = [name for name in ["initial_loss_ok", "grads_nonzero", "update_ratio_ok",
                                         "overfits_small_batch", "beats_baseline"] if not rep[name]]
    return rep
