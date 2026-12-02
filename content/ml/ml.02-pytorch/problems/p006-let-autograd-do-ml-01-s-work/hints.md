## Hint 1

Autograd fills `.grad` only for leaf tensors with `requires_grad=True`. The caller's tensors do not have it and must not get it. How do
you make a copy of a tensor that is a fresh leaf and does require a gradient?

## Hint 2

`v.detach().clone().requires_grad_(True)` gives such a copy. Build the forward pass from the copies, take `F.cross_entropy` (which
averages over the batch), call `backward()`, then read `.grad` of every copy.

## Hint 3

```text
p = {name: fresh leaf copy of v that requires grad}
logits = tanh(X @ p.W1 + p.b1) @ p.W2 + p.b2
loss = cross_entropy(logits, y)
loss.backward()
return loss.item(), {name: p[name].grad}
```
