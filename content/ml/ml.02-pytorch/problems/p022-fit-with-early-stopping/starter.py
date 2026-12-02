import torch
from torch import nn


def fit(model, train_loader, val_loader, epochs=20, lr=2e-3, patience=None):
    """Train with AdamW + CrossEntropyLoss; history = [{"epoch", "train_loss", "val_loss", "val_acc"}, ...].
    With patience: keep a copy of the best state_dict, stop after `patience` epochs without improvement, restore the best."""
    history = []
    return history
