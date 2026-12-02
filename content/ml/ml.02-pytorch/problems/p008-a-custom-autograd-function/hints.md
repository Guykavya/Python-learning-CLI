## Hint 1

What does the backward pass need to know to decide "inside or outside"? The output is not enough (a clamped value `1.0` could be an
input of `1.0` or of `3.0`). Where do you keep the input, and where do you keep `lo` and `hi` (which are not tensors)?

## Hint 2

`ctx.save_for_backward(x)` for tensors; plain attributes `ctx.lo = lo` for numbers. In `backward`, build a mask
`(x >= lo) & (x <= hi)` and multiply `grad_out` by it (convert the mask to `grad_out`'s dtype).

## Hint 3

```text
forward(ctx, x, lo, hi):
    save x; ctx.lo, ctx.hi = lo, hi
    return x.clamp(lo, hi)
backward(ctx, grad_out):
    x = saved tensor
    mask = (lo <= x <= hi) as float
    return grad_out * mask, None, None
```
