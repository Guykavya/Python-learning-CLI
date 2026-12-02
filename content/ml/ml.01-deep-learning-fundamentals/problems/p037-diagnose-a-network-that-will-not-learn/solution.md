## Approach

Each check catches a different kind of bug, and no single check catches them all; that is the point of the exercise.

- The **initial loss** catches a wrong output scale: with logits 100 times too large the network starts very confident and very wrong.
- **Zero gradients** catch a network that cannot receive any signal (all weights zero: every hidden unit outputs the same value, and
  the gradient of every weight matrix is exactly 0).
- The **update ratio** catches a learning rate that is far off: a healthy step changes the weights by a small fraction of their size
  (here 1e-2 to 4e-2); `lr = 10` changes them by 30% to 120% in one step.
- **Overfitting 20 examples** catches a model that cannot represent the data, or a bug in forward/backward/update. Without a
  non-linearity the network is a linear model, and a circle inside a ring is not linearly separable even on 20 points.
- **Beating the baseline on held-out data** catches data bugs. With shuffled labels the network is perfectly healthy, and on some seeds
  it even memorises the 20 examples, but it learns nothing that carries over to new rows (chapter section 12.2).

## Code

```python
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
    rep["initial_loss"] = net.loss(X, y)
    rep["initial_loss_ok"] = abs(rep["initial_loss"] - math.log(n_classes)) < 0.5
    _, grads = net.loss_and_grads(X, y)
    rep["grads_nonzero"] = all(float(np.max(np.abs(g))) > 1e-12 for g in grads)
    ratios = [lr * np.linalg.norm(g) / max(np.linalg.norm(p), 1e-12)
              for p, g in zip(net.params(), grads) if p.ndim == 2]
    rep["update_ratio"] = float(max(ratios))
    rep["update_ratio_ok"] = 1e-5 <= rep["update_ratio"] <= 0.1
    small = copy.deepcopy(net)
    with np.errstate(all="ignore"):
        _sgd(small, X[:20], y[:20], lr, 1000)
        rep["small_batch_loss"] = small.loss(X[:20], y[:20])
    rep["overfits_small_batch"] = bool(np.isfinite(rep["small_batch_loss"]) and rep["small_batch_loss"] < 0.1)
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
```

## Cost

About 1,300 forward and backward passes on small data: a fraction of a second here. In real projects these checks take minutes
and save days.

## Another way

The chapter's `diagnose` (section 12.1) uses Adam for the one-batch test and prints per-layer gradient norms and dead-unit shares.
Those are useful additions. The thresholds here (0.5, 0.1, `1e-5 … 0.1`) are rules of thumb fixed for this data; in your own projects,
look at the numbers rather than only the flags.
