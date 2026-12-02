## Approach

The loop of chapter section 8.1 with plain SGD. Three details decide whether it is right: one generator made from `seed`
(repeatable runs), a fresh permutation per epoch (each epoch sees the examples in a new order, so the mini-batches differ), and an
in-place update (the network keeps references to its own arrays; rebinding a local name changes nothing).

## Code

```python
import numpy as np


def train(net, X, y, Xv, yv, epochs=100, batch=32, lr=0.1, seed=0):
    rng = np.random.default_rng(seed)
    params = net.params()
    history = []
    for epoch in range(1, epochs + 1):
        order = rng.permutation(len(y))
        for start in range(0, len(y), batch):
            idx = order[start:start + batch]
            _, grads = net.loss_and_grads(X[idx], y[idx])
            for p, g in zip(params, grads):
                p -= lr * g
        history.append({
            "epoch": epoch,
            "train_loss": net.loss(X, y),
            "val_loss": net.loss(Xv, yv),
            "train_acc": float(np.mean(net.predict(X) == y)),
            "val_acc": float(np.mean(net.predict(Xv) == yv)),
        })
    return history
```

## Cost

One epoch costs about one forward and backward pass over the training set plus one forward pass over each set for the
measurements: `O(epochs · N · P)` for `P` parameters. On the moons it takes about 0.1 s.

## Another way

`idx = np.arange(N)` once, then `rng.shuffle(idx)` at the start of each epoch, is just as good (it shuffles in place). Measuring the
training loss as the average of the mini-batch losses during the epoch is cheaper and common in real code, but it mixes losses from
different moments of the epoch; measuring after the epoch, as here, gives the loss of the weights you actually have.
