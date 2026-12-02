## Approach

In the forward pass one input entry is copied to several output positions; the chain rule adds up the gradients that come back from
all those positions. So the backward of broadcasting is a **sum** over exactly the axes broadcasting created: first the leading axes NumPy
prepended, then every axis where the input had size 1. `keepdims=True` keeps those size-1 axes, so the result has the input's shape.

## Code

```python
import numpy as np


def unbroadcast(grad, shape):
    grad = np.asarray(grad)
    while grad.ndim > len(shape):
        grad = grad.sum(axis=0)
    for ax, n in enumerate(shape):
        if n == 1 and grad.shape[ax] != 1:
            grad = grad.sum(axis=ax, keepdims=True)
    return grad
```

## Cost

One pass over the gradient's entries per summed axis: `O(size of grad)`, the same as the forward broadcast.

## Another way

Compute all the axes at once: `lead = grad.ndim − len(shape)`, the axes `0 … lead−1` plus `lead + i` for every `i` with `shape[i] == 1`,
then `grad.sum(axis=axes).reshape(shape)`. One call to `sum`, same result.
