# Fix the training loop

Chapter sections 6.2 and 10.1–10.2. The `train` function below is in your `solution.py`. It runs without any error, yet the model
learns badly, and the list it returns keeps far more memory alive than it should. It contains **two** of the classic bugs from the
chapter's table. Find and fix them without changing what the function is for.

```python
def train(model, loader, optimizer, epochs, loss_fn=None):
    """Train for `epochs` epochs; return the mean training loss of each epoch as a list of floats."""
    loss_fn = loss_fn or nn.CrossEntropyLoss()
    history = []
    for epoch in range(epochs):
        model.train()
        total, n = 0, 0
        for xb, yb in loader:
            logits = model(xb)
            loss = loss_fn(logits, yb)
            loss.backward()
            optimizer.step()
            total = total + loss * len(yb)
            n += len(yb)
        history.append(total / n)
    return history
```

What "fixed" means, as the tests check it:

- At **every** optimiser step, each parameter's `.grad` equals the gradient of **that batch's** loss alone (the test recomputes it with
  a fresh backward pass on the same batch and compares).
- `history` holds plain Python `float`s, one per epoch, the mean loss per example.
- Trained by the test on the 8×8 digits (5 epochs, Adam), the model reaches test accuracy ≥ 0.80.

## Example

```text
history = train(model, loader, torch.optim.Adam(model.parameters(), lr=1e-2), epochs=5)
[type(h).__name__ for h in history]       # ['float', 'float', 'float', 'float', 'float']
history[-1] < history[0]                  # True
```
