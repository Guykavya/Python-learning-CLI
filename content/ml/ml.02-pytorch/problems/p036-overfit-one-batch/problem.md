# Overfit one batch

Chapter section 10.4, step 2: **"Overfit one batch. If you cannot, there is a bug in the model, loss, labels or update. This single
test finds most bugs."** A healthy network with enough capacity can memorise 32 examples, even with random labels, in a couple of
hundred steps. If the loss will not go near 0, something in the chain is broken.

Write `can_overfit(model, xb, yb, steps=200, lr=1e-2, threshold=0.05)`:

- Train a **copy** of `model` (`copy.deepcopy`) in train mode on the single batch `(xb, yb)` for up to `steps` steps with
  `torch.optim.Adam(copy.parameters(), lr=lr)` and `nn.functional.cross_entropy` (the usual five steps).
- Return `True` as soon as the loss of a step is below `threshold`, and `False` if it never gets there.
- The caller's `model` must be left exactly as it was (weights and mode).

## Example

```python
xb, yb = torch.randn(32, 20), torch.randint(0, 10, (32,))          # random labels: pure memorisation
healthy = nn.Sequential(nn.Linear(20, 64), nn.ReLU(), nn.Linear(64, 8), nn.ReLU(), nn.Linear(8, 10))
can_overfit(healthy, xb, yb)       # True    (loss reaches ~0.0002 within 200 steps)
can_overfit(detached, xb, yb)      # False   (same layers, but forward has .detach() before the last layer: loss stays ~1.6)
```
