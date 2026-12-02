## Hint 1

What two things must you remember while walking through the list? (The best loss so far, and the epoch where it happened.) How do
you count epochs from 1 with `enumerate`?

## Hint 2

Do the "is it a new best?" step first, then the "is the best too old?" check, in **every** epoch, also in an epoch that just set a
new best (that is what makes `patience = 0` stop at epoch 1).

## Hint 3

```text
check input (empty -> ValueError, patience < 0 -> ValueError)
best = +inf; best_epoch = 0
for e, loss in enumerate(val_losses, start=1):
    if loss < best - min_delta: best, best_epoch = loss, e
    if e - best_epoch >= patience: return (e, best_epoch)
return (len(val_losses), best_epoch)
```
