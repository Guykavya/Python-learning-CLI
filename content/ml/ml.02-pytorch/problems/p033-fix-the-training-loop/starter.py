import torch
from torch import nn


def train(model, loader, optimizer, epochs, loss_fn=None):
    """Train for `epochs` epochs; return the mean training loss of each epoch as a list of floats."""
    loss_fn = loss_fn or nn.CrossEntropyLoss()
    history = []
    for epoch in range(epochs):
        model.train()
        total, n = 0, 0
        for xb, yb in loader:
            logits = model(xb)
            loss = loss_fn(logits, yb)
            loss.backward()
            optimizer.step()
            total = total + loss * len(yb)
            n += len(yb)
        history.append(total / n)
    return history
