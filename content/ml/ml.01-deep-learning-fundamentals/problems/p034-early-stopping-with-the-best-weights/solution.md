## Approach

Keep the best loss and its epoch. The age of the best is `e − best_epoch`; stop as soon as it reaches `patience`. Strict `<` gives
the tie rule for free, and NaN never passes `<`.

## Code

```python
def early_stop(val_losses, patience, min_delta=0.0):
    if len(val_losses) == 0:
        raise ValueError("no validation losses")
    if patience < 0:
        raise ValueError("patience must be 0 or more")
    best, best_epoch = float("inf"), 0
    for epoch, loss in enumerate(val_losses, start=1):
        if loss < best - min_delta:
            best, best_epoch = loss, epoch
        if epoch - best_epoch >= patience:
            return epoch, best_epoch
    return len(val_losses), best_epoch
```

## Cost

`O(n)` for `n` epochs, `O(1)` memory. In a real trainer the same two lines run once per epoch, and a copy of the weights is saved
whenever `best_epoch` changes (chapter section 10.1, `train2`).

## Another way

A counter of "bad epochs" (`bad += 1` without improvement, `bad = 0` on a new best, stop when `bad >= patience`) is the same rule for
`patience ≥ 1`. It differs only at `patience = 0`, if the check sits inside the "no improvement" branch. That is why the statement
pins the order.
