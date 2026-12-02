import numpy as np


def train(net, X, y, Xv, yv, epochs=100, batch=32, lr=0.1, seed=0):
    rng = np.random.default_rng(seed)
    params = net.params()
    history = []
    for epoch in range(1, epochs + 1):
        order = rng.permutation(len(y))                        # a new shuffle every epoch
        for start in range(0, len(y), batch):
            idx = order[start:start + batch]
            _, grads = net.loss_and_grads(X[idx], y[idx])
            for p, g in zip(params, grads):
                p -= lr * g                                    # in place: the network sees the change
        history.append({
            "epoch": epoch,
            "train_loss": net.loss(X, y),
            "val_loss": net.loss(Xv, yv),
            "train_acc": float(np.mean(net.predict(X) == y)),
            "val_acc": float(np.mean(net.predict(Xv) == yv)),
        })
    return history
