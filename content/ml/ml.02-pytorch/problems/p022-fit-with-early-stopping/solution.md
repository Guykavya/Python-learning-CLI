## Approach

`fit` is two calls of `run_epoch` per epoch plus bookkeeping. Early stopping needs a **copy** of the weights at the best epoch:
`state_dict()` returns tensors that share memory with the live parameters, so storing it without `clone()` stores weights that keep
changing. The patience counter resets at every improvement; the loop stops after `patience` non-improving epochs in a row; the best
copy is loaded before returning, so the caller gets the best model, not the last one.

## Code

```python
import torch
from torch import nn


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


def fit(model, train_loader, val_loader, epochs=20, lr=2e-3, patience=None):
    opt = torch.optim.AdamW(model.parameters(), lr=lr)
    loss_fn = nn.CrossEntropyLoss()
    history, best, best_state, bad = [], float("inf"), None, 0
    for ep in range(epochs):
        tl, _ = run_epoch(model, train_loader, loss_fn, opt)
        vl, va = run_epoch(model, val_loader, loss_fn)
        history.append({"epoch": ep + 1, "train_loss": tl, "val_loss": vl, "val_acc": va})
        if patience is not None:
            if vl < best - 1e-6:
                best, bad = vl, 0
                best_state = {k: v.detach().clone() for k, v in model.state_dict().items()}
            else:
                bad += 1
                if bad >= patience:
                    break
    if best_state is not None:
        model.load_state_dict(best_state)
    return history
```

## Cost

Per epoch: one training pass and one evaluation pass. Each improvement copies the weights once (memory: one extra model).

## Another way

`copy.deepcopy(model)` at each improvement and return that copy, or `torch.save(model.state_dict(), "best.pt")` to disk, which also
survives a crash (section 7.3: "save the best-so-far model by validation score"). Monitoring validation **accuracy** instead of loss is
common too; loss is smoother and reacts earlier to overconfidence.
