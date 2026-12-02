# A training loop on two moons

Chapter section 8.1. Every deep network is trained by the same loop: shuffle, cut into mini-batches, forward, backward, step,
then measure on data the network never trains on. Write that loop.

Write `train(net, X, y, Xv, yv, epochs=100, batch=32, lr=0.1, seed=0)`:

1. Make one generator, `rng = np.random.default_rng(seed)`.
2. For each epoch (numbered from 1): draw a **new** permutation of the training indices, and walk through it in slices of `batch`
   (the last slice may be smaller).
3. For each mini-batch: `loss, grads = net.loss_and_grads(X[idx], y[idx])`, then plain SGD **in place** on every parameter:
   `p -= lr * g` for `p, g` in `zip(net.params(), grads)`.
4. At the end of each epoch append a dict to the history:
   `{"epoch": e, "train_loss": ..., "val_loss": ..., "train_acc": ..., "val_acc": ...}` (plain floats).
   Losses come from `net.loss(X, y)`; accuracy is the share of `net.predict(X) == y`.
5. Return the list of dicts.

The validation set (`Xv`, `yv`) is only measured, never trained on.

## The network you receive

The test passes a network object (you do not write it). It has:

| Method | Does |
|---|---|
| `net.params()` | list of the parameter arrays `[W0, b0, W1, b1, ...]` (the network's own arrays) |
| `net.loss_and_grads(X, y)` | `(mean cross-entropy, list of gradients in the order of params())` |
| `net.loss(X, y)` | mean cross-entropy, nothing changes |
| `net.predict(X)` | predicted class per row |

## Example

```text
X, y = make_moons(n_samples=500, noise=0.2, random_state=0)
net = MLP([2, 16, 16, 2], seed=0)
h = train(net, X[:300], y[:300], X[300:], y[300:])
len(h)                 -> 100
h[0]["epoch"]          -> 1
h[-1]["val_acc"]       -> about 0.97 (the tests ask for at least 0.90 on three seeds)
```

The tests also check that every training row is used exactly once per epoch, that the shuffle changes between epochs, that the
same `seed` repeats a run exactly, and that no validation row ever reaches `loss_and_grads`.
