import torch


def run_epoch(model, loader, loss_fn, optimizer=None):
    """One epoch. Training if optimizer is given (zero_grad, forward, loss, backward, step), else evaluation
    (eval mode, no_grad). Returns (mean loss per example, accuracy) as floats."""
    total_loss, correct, n = 0.0, 0, 0
    # ...
    return 0.0, 0.0
