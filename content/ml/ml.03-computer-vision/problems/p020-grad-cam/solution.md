## Approach

Split the forward pass at the feature maps. Detaching them and asking for gradients makes them a leaf of a small graph that contains only
the head, so `torch.autograd.grad` gives `∂score_c/∂A` directly, and no parameter accumulates a `.grad` that could leak into a later
training step. Averaging the gradient over positions measures how much each channel, as a whole, supports class `c`; the weighted sum puts
that support back onto the positions where the channel is active; the ReLU keeps the evidence **for** the class.

## Code

```python
import torch
import torch.nn.functional as F


def grad_cam(model, x, c=None):
    model.eval()
    maps = model.features(x).detach().requires_grad_(True)       # (1, K, h, w), a leaf we can differentiate against
    logits = model.head(maps)
    c = int(logits.argmax(1)) if c is None else int(c)
    grad, = torch.autograd.grad(logits[0, c], maps)               # d score_c / d maps; parameters get no .grad
    w = grad.mean(dim=(2, 3))[0]                                  # (K,): one weight per channel
    cam = F.relu((w[:, None, None] * maps[0]).sum(0)).detach()    # (h, w)
    top = cam.max()
    if top > 0:
        cam = cam / top
    return cam, c, w.detach()
```

## Complexity

One forward pass through `features`, one through `head`, one backward pass through `head` only: cheaper than a full backward pass.

## Another way

The chapter (section 7.2) keeps the full graph: `maps.retain_grad()`, `model.zero_grad(); logits[0, c].backward()`, then `maps.grad`.
That also works but leaves gradients on the head's parameters, so call `model.zero_grad()` again afterwards. For models that are not split
into `features` and `head`, register a forward hook on the last convolutional layer to keep its output and a tensor hook
(`out.register_hook`) to keep its gradient; that is how libraries such as `pytorch-grad-cam` do it.

Always check the map with an occlusion test before trusting it (section 7.3): hiding the peak region should lower the class score more
than hiding a random region.
