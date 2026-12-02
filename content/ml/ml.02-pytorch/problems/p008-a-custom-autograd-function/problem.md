# A custom autograd.Function

Chapter section 2.5. When you write an operation yourself, you subclass `torch.autograd.Function` and give it two static methods:
`forward(ctx, ...)` computes the result and saves what the backward pass will need (`ctx.save_for_backward(...)`); `backward(ctx,
grad_out)` returns **one gradient per input of `forward`** (and `None` for inputs that are not tensors needing a gradient).
`torch.autograd.gradcheck` then checks the hand-written backward against finite differences in float64.

Write `class ClampSTE(torch.autograd.Function)`, used as `ClampSTE.apply(x, lo, hi)` with `lo` and `hi` Python floats:

- **forward:** clamp `x` into `[lo, hi]`: values below `lo` become `lo`, above `hi` become `hi`.
- **backward:** pass the incoming gradient through where `lo <= x <= hi`, and give **0** where `x` was outside the range. Return
  `(grad_x, None, None)`: `lo` and `hi` get no gradient.

Do not call `torch.clamp`'s own backward: write the backward yourself with the saved input.

## Example

```python
x = torch.tensor([-2.0, -0.5, 0.5, 3.0], requires_grad=True)
y = ClampSTE.apply(x, -1.0, 1.0)
y.tolist()                       # [-1.0, -0.5, 0.5, 1.0]
(y * torch.tensor([1.0, 2.0, 3.0, 4.0])).sum().backward()
x.grad.tolist()                  # [0.0, 2.0, 3.0, 0.0]
```

(A full straight-through estimator would also **round** in the forward pass, as in quantisation, while keeping this backward. Then the
backward is deliberately not the true derivative and `gradcheck` would fail on purpose; here forward and backward agree.)
