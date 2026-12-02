# Let autograd do ml.01's work

Chapter sections 2.1, 2.3 and 2.4 (and 3.4 for the loss). In ml.01 you derived the gradients of a 2-layer network by hand. Here
autograd does it.

Write `grads(params, X, y)`:

- `params` is a dict of float64 tensors `{"W1": (d, h), "b1": (h,), "W2": (h, C), "b2": (C,)}` **without** `requires_grad`.
- `X` is a float64 tensor `(N, d)`, `y` a `long` tensor `(N,)` of class indices.
- The network is `logits = tanh(X @ W1 + b1) @ W2 + b2`, and the loss is the **mean** cross-entropy over the batch
  (`F.cross_entropy(logits, y)`).
- Return a pair `(loss, g)`: `loss` a Python float, `g` a dict with the same four keys holding the gradient tensors (same shapes as the
  parameters).
- Leave the caller's tensors as they were: after the call, `params["W1"].requires_grad` is still `False` and `.grad` is still `None`.
  Calling `grads` twice gives the same answer.

## Example

```python
params = {"W1": torch.tensor([[0.5, -1.0], [0.25, 0.75]], dtype=torch.float64), "b1": torch.tensor([0.1, -0.2], dtype=torch.float64),
          "W2": torch.tensor([[1.5, -0.5], [-0.5, 1.0]], dtype=torch.float64), "b2": torch.zeros(2, dtype=torch.float64)}
X = torch.tensor([[1.0, -2.0]], dtype=torch.float64); y = torch.tensor([1])
loss, g = grads(params, X, y)
round(loss, 4)              # 1.8558
g["b2"].tolist()            # about [0.8437, -0.8437]   (softmax minus one-hot, ml.01 section 4)
```

The test compares every gradient with the hand formula of ml.01 (softmax minus one-hot, then back through `tanh`).
