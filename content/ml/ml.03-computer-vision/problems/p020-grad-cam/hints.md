## Hint 1

You need the gradient with respect to the **feature maps**, not the input and not the weights. How do you make `A` something autograd can
differentiate against? Then: which dimensions do you average over to get one number per channel?

## Hint 2

`A = model.features(x).detach().requires_grad_(True)` makes the maps a leaf; `logits = model.head(A)`; `torch.autograd.grad(logits[0, c],
A)` returns the gradient without touching any parameter's `.grad`. The weights are `grad.mean(dim=(2, 3))[0]`; the weighted sum over
channels is `(w[:, None, None] * A[0]).sum(0)`.

## Hint 3

```text
model.eval()
A = features(x).detach().requires_grad_(True); logits = head(A)
c = argmax(logits) if c is None
G = autograd.grad(logits[0, c], A)[0]
w = G.mean over (h, w) -> (K,)
cam = relu(sum_k w_k * A_k); if cam.max() > 0: cam = cam / cam.max()
return cam.detach(), int(c), w.detach()
```
