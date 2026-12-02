import torch


def accumulate_grads(model, loss_fn, X, y, k):
    """Clear grads; for each of k equal micro-batches: forward, loss / k, backward. No step. Return the total loss (float)."""
    total = 0.0
    size = len(X) // k
    for i in range(k):
        xb, yb = X[i * size:(i + 1) * size], y[i * size:(i + 1) * size]
        loss = loss_fn(model(xb), yb)
        loss.backward()
        total += loss.item()
    return total
