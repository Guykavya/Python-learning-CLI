## Approach

One function for both modes: the optimiser's presence decides. `model.train(flag)` switches dropout and batch norm;
`torch.set_grad_enabled(flag)` switches graph recording. Inside, the five steps in their fixed order. The totals are **per example**:
`loss.item()` is a batch mean, so it is multiplied back by the batch size; otherwise a small last batch would count as much as a full one.

## Code

```python
import torch


def run_epoch(model, loader, loss_fn, optimizer=None):
    training = optimizer is not None
    model.train(training)
    total_loss, correct, n = 0.0, 0, 0
    with torch.set_grad_enabled(training):
        for xb, yb in loader:
            logits = model(xb)
            loss = loss_fn(logits, yb)
            if training:
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
            total_loss += loss.item() * len(yb)
            correct += (logits.argmax(1) == yb).sum().item()
            n += len(yb)
    return total_loss / n, correct / n
```

## Cost

Training: one forward and one backward pass per batch, about 3× the forward cost. Evaluation: forward only, and less memory because no
graph is kept.

## Another way

Two separate functions, `train_epoch` and `evaluate`, are clearer to a beginner and duplicate about five lines. `zero_grad()` may also
come right after `step()` instead of before the forward pass; what matters is that it happens once per batch before `backward()`.
