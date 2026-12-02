import math


def curve_verdict(train_loss, val_loss):
    train, val = list(train_loss), list(val_loss)
    if len(train) != len(val) or len(train) < 2:
        raise ValueError(f"need two sequences of the same length >= 2, got {len(train)} and {len(val)}")
    if any(not math.isfinite(v) for v in train + val) or train[-1] > train[0]:
        return "diverged"
    if train[-1] > 0.5 * train[0]:
        return "underfit"
    if val[-1] > 1.1 * min(val) or val[-1] > 2 * train[-1]:
        return "overfit"
    return "good"
