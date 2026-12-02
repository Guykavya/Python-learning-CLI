# Early stopping with the best weights

Chapter section 10.3. Early stopping watches the validation loss after every epoch. It stops when the best loss so far is
`patience` epochs old, and then restores the weights saved at the best epoch. The rule is simple, but off-by-one errors are easy.
Write the decision part.

Write `early_stop(val_losses, patience, min_delta=0.0)` that returns `(stop_epoch, best_epoch)`, both counted **from 1**:

1. Go through the losses in order. Epoch `e` is a **new best** if its loss is `< best − min_delta` (strictly smaller; a tie is not
   an improvement, so the earlier epoch stays the best; `NaN` is never an improvement).
2. **After** that update, in every epoch: if `e − best_epoch ≥ patience`, stop and return `(e, best_epoch)`.
3. If the rule never fires, return `(len(val_losses), best_epoch)`.
4. An empty list or a negative `patience` raises `ValueError`.

`best_epoch` is the epoch whose weights you would restore. With `patience = 0` the rule fires at epoch 1 (the best is 0 epochs old).

## Example

```text
early_stop([1.0, 0.8, 0.9, 0.7, 0.75, 0.76, 0.74, 0.8], 3)  -> (7, 4)
```

The best loss is 0.7 at epoch 4. Epochs 5, 6 and 7 do not beat it; at epoch 7 the best is 3 epochs old, so training stops there and
the weights of epoch 4 are restored. (The chapter's run: best at epoch 44, patience 8, stopped after epoch 52.)
