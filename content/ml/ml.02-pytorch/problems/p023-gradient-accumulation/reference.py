import torch


def accumulate_grads(model, loss_fn, X, y, k):
    model.zero_grad()
    size = len(X) // k
    total = 0.0
    for i in range(k):
        xb, yb = X[i * size:(i + 1) * size], y[i * size:(i + 1) * size]
        loss = loss_fn(model(xb), yb) / k
        loss.backward()
        total += loss.item()
    return total
