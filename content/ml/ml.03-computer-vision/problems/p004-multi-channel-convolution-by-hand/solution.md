## Approach

Pad once, then visit every output position. For position `(i, j)` the window starts at `(i·stride, j·stride)` in the padded input and
covers `k x k` pixels of **every** input channel. The filter of output channel `co` has exactly that shape, so one element-wise product
and one sum give the output value; the bias is added once per output value.

## Code

```python
import torch
import torch.nn.functional as F


def conv2d_naive(x, weight, bias, padding=0, stride=1):
    N, C_in, H, W = x.shape
    C_out, _, k, _ = weight.shape
    xp = F.pad(x, (padding,) * 4)
    H_out = (H + 2 * padding - k) // stride + 1
    W_out = (W + 2 * padding - k) // stride + 1
    out = torch.zeros(N, C_out, H_out, W_out, dtype=x.dtype)
    for n in range(N):
        for co in range(C_out):
            for i in range(H_out):
                for j in range(W_out):
                    window = xp[n, :, i * stride:i * stride + k, j * stride:j * stride + k]
                    out[n, co, i, j] = (window * weight[co]).sum() + bias[co]
    return out
```

## Complexity

`N · C_out · H_out · W_out` windows, each `C_in · k · k` multiplications: O(N · C_out · H_out · W_out · C_in · k²). The same count as
the library, but every step goes through the Python interpreter, so it is thousands of times slower: fine for checking, never for
training.

## Another way

`F.unfold` cuts every window into a column at once (`im2col`); the convolution is then **one matrix product**:
`(weight.view(C_out, -1) @ F.unfold(x, k, padding=padding, stride=stride))` reshaped to `(N, C_out, H_out, W_out)`, plus the bias. This is
how fast libraries reduce convolutions to matrix multiplication.
