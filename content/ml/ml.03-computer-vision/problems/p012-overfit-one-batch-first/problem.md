# Overfit one batch first

Chapter section 5.3. Before any long training run, train on **one** batch of 32 images for 100 steps. A correct model and loop drive
the loss to nearly zero; if they cannot, something is broken (frozen weights, a bottleneck, wrong labels, a missing `zero_grad`), and no
amount of tuning will help.

Write `overfit_check(model, xb, yb, steps=100, lr=1e-2)` in `solution.py`:

- Put the model in train mode and create `torch.optim.Adam` over the parameters that have `requires_grad=True`, with learning rate `lr`.
- Do exactly `steps` training steps on the same batch: forward, `F.cross_entropy(logits, yb)`, `zero_grad`, `backward`, `step`.
- Return the loss of the **last** step (computed before that step's update) as a plain Python `float`.

The test runs it on a healthy small CNN (expects a final loss below 0.05) and on a broken one, whose first convolution is frozen and whose
head squeezes everything through **one** unit (expects a loss that stays far above 0.05). Your function must report both honestly.

Use only torch (no scikit-learn, SciPy or pandas, M1).

## Example

```python
loss = overfit_check(healthy_cnn, X[:32], y[:32])          # about 0.0025 (seed-dependent): the model can memorise 32 images
loss = overfit_check(broken_cnn, X[:32], y[:32])           # about 2.2: one unit cannot separate 10 classes
overfit_check(model, xb, yb, steps=5, lr=0.0)              # with lr 0 nothing changes: the loss of the untouched model
```
