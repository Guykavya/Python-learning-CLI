## Approach

Autograd needs leaf tensors with `requires_grad=True`. Making them **copies** keeps the caller's data plain and makes every call
start from empty `.grad` boxes, so repeated calls cannot accumulate (section 2.2). The forward pass is one line; `backward()` does the
work of ml.01 sections 5 and 6.

## Code

```python
import torch
import torch.nn.functional as F


def grads(params, X, y):
    p = {k: v.detach().clone().requires_grad_(True) for k, v in params.items()}
    logits = torch.tanh(X @ p["W1"] + p["b1"]) @ p["W2"] + p["b2"]
    loss = F.cross_entropy(logits, y)
    loss.backward()
    return loss.item(), {k: v.grad for k, v in p.items()}
```

## Cost

One forward and one backward pass: about twice the cost of the forward, O(N·d·h + N·h·C). The hand formula costs the same; autograd
saves the derivation and its bugs, not time.

## Another way

`torch.autograd.grad(loss, list(p.values()))` returns the gradients as a tuple without touching any `.grad` attribute (section 2.5);
zip them with the keys. It is the cleaner choice inside a function, because nothing is left behind on the tensors.
