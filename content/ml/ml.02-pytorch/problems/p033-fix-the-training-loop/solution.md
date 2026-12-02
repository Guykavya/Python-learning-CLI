## Approach

Compare the loop with the five-step sentence: zero, forward, loss, backward, step. **Bug 1:** no `zero_grad()`, so `.grad` holds the
sum of every gradient since the start; each step pushes in a mixture of old directions (the chapter measured a final loss of 307 and
chance accuracy). **Bug 2:** `total = total + loss * len(yb)` keeps a tensor; each addition links the new batch's graph to the old ones,
so nothing is ever freed (bug 10), and `history` ends up holding tensors.

## Code

```python
def train(model, loader, optimizer, epochs, loss_fn=None):
    loss_fn = loss_fn or nn.CrossEntropyLoss()
    history = []
    for epoch in range(epochs):
        model.train()
        total, n = 0.0, 0
        for xb, yb in loader:
            optimizer.zero_grad()
            logits = model(xb)
            loss = loss_fn(logits, yb)
            loss.backward()
            optimizer.step()
            total += loss.item() * len(yb)
            n += len(yb)
        history.append(total / n)
    return history
```

## Cost

Unchanged: one forward and backward per batch. Memory now stays constant per batch instead of growing with every batch of the epoch.

## Another way

`optimizer.zero_grad()` right after `optimizer.step()` is equivalent (gradients are cleared before the next backward). `loss.detach()`
instead of `loss.item()` drops the graph but keeps a tensor, so the history would still need `float(...)`. A cheap guard for the first
bug, from section 10.2: print `p.grad.norm()` on two consecutive steps on the same batch; if it doubles, gradients are accumulating.
