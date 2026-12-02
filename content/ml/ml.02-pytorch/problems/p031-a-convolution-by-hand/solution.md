## Approach

Slide the window over every valid top-left position; at each, multiply the patch by the kernel and sum. With no padding and stride 1
there are `H − kh + 1` row positions and `W − kw + 1` column positions, which is the formula of section 9.1 with `p = 0`, `s = 1`. The
kernel is used as it is, which matches `F.conv2d` (cross-correlation). For a learned kernel the difference does not matter (the network
simply learns the flipped weights), but it matters when you compare with a library or port weights.

## Code

```python
import torch


def conv2d_naive(img, kernel):
    H, W = img.shape
    kh, kw = kernel.shape
    out = torch.empty(H - kh + 1, W - kw + 1, dtype=img.dtype)
    for i in range(H - kh + 1):
        for j in range(W - kw + 1):
            out[i, j] = (img[i:i + kh, j:j + kw] * kernel).sum()
    return out
```

## Cost

O((H − kh + 1)(W − kw + 1) · kh · kw) multiplications, and a Python loop per output pixel: fine for 8×8, far too slow for real images.

## Another way

Vectorised with `unfold` (the "im2col" trick libraries use): `patches = img.unfold(0, kh, 1).unfold(1, kw, 1)` has shape
`(H − kh + 1, W − kw + 1, kh, kw)`, and `(patches * kernel).sum((-1, -2))` is the whole output in one line. A true convolution would be
the same with `kernel.flip(0, 1)`.
