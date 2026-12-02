## Approach

The backward pass needs the **input** (the output cannot tell an input of 1 from one of 3), so `forward` saves it with
`ctx.save_for_backward`. Numbers that are not tensors go on `ctx` as attributes. `backward` returns one value per input of `forward`:
the masked gradient for `x`, and `None` for `lo` and `hi`.

## Code

```python
import torch


class ClampSTE(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x, lo, hi):
        ctx.save_for_backward(x)
        ctx.lo, ctx.hi = lo, hi
        return x.clamp(lo, hi)

    @staticmethod
    def backward(ctx, grad_out):
        x, = ctx.saved_tensors
        inside = (x >= ctx.lo) & (x <= ctx.hi)
        return grad_out * inside.to(grad_out.dtype), None, None
```

## Cost

Forward and backward are both one pass over the elements. Saving `x` costs one tensor of memory until the backward pass.

## Another way

`torch.where(inside, grad_out, torch.zeros_like(grad_out))` instead of the multiplication. For a true straight-through estimator for
quantisation, the forward would be `x.clamp(lo, hi).round()` with the same backward; then `gradcheck` fails by design, because the
backward is an approximation chosen so that training can push values across rounding steps.
