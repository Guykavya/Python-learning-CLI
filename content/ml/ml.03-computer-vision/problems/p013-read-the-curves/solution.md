## Approach

Each rule encodes one row of the chapter's table. Divergence comes first because a run that blew up makes every other reading
meaningless (and `nan` compares `False` with everything). Underfitting is judged on the **training** loss alone: if the model cannot fit
the data it trains on, the validation loss tells you nothing new. Overfitting has two faces: the validation loss turned up after its best
epoch, or it sits far above the training loss.

## Code

```python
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
```

## Complexity

O(E) for E epochs.

## Another way

Real tools look at the curves' **trends** (the slope of the last few epochs, the epoch of the minimum) rather than end points, and they
smooth noisy curves first. The thresholds (halve, +10%, twice) are judgement calls; what matters is to write them down, so that two
people reading the same plot reach the same decision.
