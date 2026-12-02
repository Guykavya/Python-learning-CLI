import numpy as np


def train(net, X, y, Xv, yv, epochs=100, batch=32, lr=0.1, seed=0):
    """Mini-batch SGD on `net`. Return a list with one dict per epoch:
    {"epoch", "train_loss", "val_loss", "train_acc", "val_acc"}."""
    history = []
    # for each epoch: shuffle, cut into mini-batches, loss_and_grads, update in place, then measure
    return history
