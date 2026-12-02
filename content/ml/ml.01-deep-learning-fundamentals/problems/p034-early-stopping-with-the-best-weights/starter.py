def early_stop(val_losses, patience, min_delta=0.0):
    """Return (stop_epoch, best_epoch), both counted from 1."""
    return len(val_losses), 0
