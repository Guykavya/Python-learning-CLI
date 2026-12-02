# The loop from memory

Chapter sections 6.1 and 6.2. Every training script is the same five steps per batch: **zero the gradients, forward, loss, backward,
step**. Evaluation is the same loop without the last three, in eval mode and without a graph.

Write `run_epoch(model, loader, loss_fn, optimizer=None)` that runs **one epoch** and returns `(mean_loss, accuracy)` as Python floats:

- `optimizer` given → **training**: `model.train()`, and for each batch `zero_grad`, forward, loss, `backward`, `step`.
- `optimizer is None` → **evaluation**: `model.eval()` and no graph recorded (`torch.no_grad()`), no update.
- `loader` yields `(xb, yb)` with `yb` the class indices; the model outputs logits `(B, C)`; prediction = `argmax` over dim 1.
- `mean_loss` is the mean loss **per example** over the epoch: each batch's (mean) loss weighted by its size, divided by the number of
  examples. `accuracy` is correct predictions / examples. Use the loss **computed during the batch** (before the step).

Try writing it without looking at the chapter first.

## Example

A model that always outputs logits `[1, 0]` (weights 0, bias `[1, 0]`), labels `[0, 0, 1, 0, 1]` in batches of 3 and 2:

```text
loss for label 0: ln(1 + e^-1) = 0.3133      loss for label 1: ln(1 + e^1) = 1.3133
batch means: [0, 0, 1] -> 0.6466   [0, 1] -> 0.8133
per-example mean: (3 * 0.3133 + 2 * 1.3133) / 5 = 0.7133     (NOT the mean of batch means, 0.7300)
accuracy: always predicts class 0 -> 3 / 5 = 0.6
run_epoch(model, loader, nn.CrossEntropyLoss())   ->  (0.7133, 0.6)
```
