# no_grad for a moving average

Chapter sections 2.3, 1.6 and 3.1. Many training recipes keep a second copy of the model, the **target** (or "EMA") model, whose
weights follow the trained (**online**) model slowly:

```text
target_param = tau * target_param + (1 - tau) * online_param      for every parameter, tau close to 1
```

This update is bookkeeping, not learning: it must not be recorded by autograd. Write `ema_update(target, online, tau)`:

- `target` and `online` are two `nn.Module`s with the same architecture (their `parameters()` come in the same order).
- Change every parameter of `target` **in place** by the formula. Return nothing.
- Do it inside `torch.no_grad()`: afterwards the target's parameters are still leaves with no `grad_fn`.
- Leave `online` alone: its weights **and** any gradients it already has stay as they were.

## Example

```python
target, online = nn.Linear(1, 1), nn.Linear(1, 1)
with torch.no_grad():
    target.weight.fill_(1.0); target.bias.fill_(0.0)
    online.weight.fill_(3.0); online.bias.fill_(2.0)
ema_update(target, online, 0.75)
target.weight.item(), target.bias.item()      # (1.5, 0.5)     0.75*1 + 0.25*3 = 1.5,  0.75*0 + 0.25*2 = 0.5
```

Without `no_grad`, an in-place change of a parameter raises
`RuntimeError: a leaf Variable that requires grad is being used in an in-place operation`.
