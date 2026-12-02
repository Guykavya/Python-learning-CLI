## Hint 1

What is the only difference between a training epoch and an evaluation epoch? Which two switches does evaluation need, and why are
they different switches (section 3.2)?

## Hint 2

`model.train(training)` sets the mode from a boolean; `torch.set_grad_enabled(training)` turns graph recording on or off for a block.
Inside the batch loop keep three running totals: `loss.item() * len(yb)`, the number of correct predictions, and the number of examples.

## Hint 3

```text
training = optimizer is not None
model.train(training)
with set_grad_enabled(training):
    for xb, yb in loader:
        logits = model(xb); loss = loss_fn(logits, yb)
        if training: zero_grad; loss.backward(); step
        total += loss.item() * len(yb); correct += (argmax == yb).sum(); n += len(yb)
return total / n, correct / n
```
