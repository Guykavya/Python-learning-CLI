def early_stop(val_losses, patience, min_delta=0.0):
    if len(val_losses) == 0:
        raise ValueError("no validation losses")
    if patience < 0:
        raise ValueError("patience must be 0 or more")
    best, best_epoch = float("inf"), 0
    for epoch, loss in enumerate(val_losses, start=1):
        if loss < best - min_delta:                 # strictly better: a tie keeps the earlier epoch (NaN is never better)
            best, best_epoch = loss, epoch
        if epoch - best_epoch >= patience:
            return epoch, best_epoch
    return len(val_losses), best_epoch
