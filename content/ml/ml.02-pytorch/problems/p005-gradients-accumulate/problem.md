# Gradients accumulate

Chapter sections 2.1 and 2.2. Every `backward()` **adds** the new gradient into `.grad` of each leaf tensor. Nothing clears it unless
you do: `w.grad.zero_()` or `w.grad = None` (what `optimizer.zero_grad()` does by default).

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first.

```python
import torch

w = torch.tensor([1.0, -2.0], requires_grad=True)
x = torch.tensor([3.0, 0.5])

loss = (w * x).sum()
loss.backward()
print(w.grad.tolist())

loss = (w * x).sum()
loss.backward()
print(w.grad.tolist())

loss = (w ** 2).sum()
loss.backward()
print(w.grad.tolist())

w.grad = None
print(w.grad)

loss = 2 * (w * x).sum()
loss.backward()
print(w.grad.tolist())
print(x.grad is None)
```

The gradient of `(w * x).sum()` with respect to `w` is `x`; the gradient of `(w ** 2).sum()` is `2 * w`.

## Example

With `w = [1.0]`, `loss = (3 * w).sum()` and two `backward()` calls in a row, `w.grad.tolist()` prints `[6.0]`.

## After you answer

In a training loop, which line of this program plays the role of `optimizer.zero_grad()`? What would training do without it?
