## Walk-through

Each symptom points to a mechanism, and each mechanism has a cheap check:

| story | bug | the check |
|---|---|---|
| 1 `nan` | learning rate too high | loss and gradient norm per step; `isfinite` |
| 2 stuck at 2.30 | nothing updates (no step, wrong parameters, dead units) | overfit one batch; weights before and after a step |
| 3 train ≫ val | overfitting | train/validation curves; validation in eval mode |
| 4 oscillation | sorted data, no shuffle | labels of the first batches |
| 5 frozen layers | `.detach()` in forward | parameters with `grad is None` |
| 6 slow, worse | softmax before `CrossEntropyLoss` | outputs are probabilities, not logits |

The habit the chapter teaches is to **confirm before fixing**: a check that takes ten seconds tells you which of the ten bugs you have,
while guessing (changing the architecture, the optimiser, the data) wastes hours and can hide the real bug.
