# Gradient accumulation

Chapter section 6.3. When a batch of 64 does not fit in memory, run it as `k` micro-batches of `64 / k`: gradients **add** into
`.grad`, so after `k` backward passes `.grad` holds the sum. With a **mean** loss, each micro-batch loss must be divided by `k`; then
the accumulated gradient equals the gradient of one big batch, exactly (up to rounding).

Write `accumulate_grads(model, loss_fn, X, y, k)`:

- `loss_fn` returns the **mean** loss of a batch (like `nn.CrossEntropyLoss()` or `nn.MSELoss()`).
- `len(X)` is divisible by `k`. Split `X` and `y` into `k` consecutive micro-batches of equal size.
- First clear any gradients the model already has. Then, for each micro-batch: forward, loss divided by `k`, backward.
  Exactly **`k` forward calls**, each on a micro-batch (never the whole batch at once).
- Do not step. Return the total loss of the big batch as a float (the sum of the divided micro-batch losses).

Afterwards every parameter's `.grad` must equal what one forward and backward pass on all of `X` would give.

## Example

```python
model = nn.Linear(3, 2).double(); lf = nn.CrossEntropyLoss()
X = torch.randn(8, 3, dtype=torch.float64); y = torch.randint(0, 2, (8,))
loss = accumulate_grads(model, lf, X, y, k=4)           # 4 micro-batches of 2
g_acc = model.weight.grad.clone()
model.zero_grad(); big = lf(model(X), y); big.backward()
torch.allclose(g_acc, model.weight.grad, atol=1e-10)   # True
abs(loss - big.item()) < 1e-10                         # True
```
