# Multi-channel convolution by hand

Chapter section 2.2. A `Conv2d` layer with weight `(C_out, C_in, k, k)` computes, for every output channel and every output position,
the sum of a `(C_in, k, k)` window of the (padded) input times that channel's filter, plus the channel's bias. Each output channel mixes
**all** input channels.

Write `conv2d_naive(x, weight, bias, padding=0, stride=1)` in `solution.py` with plain loops:

- `x`: `(N, C_in, H, W)`; `weight`: `(C_out, C_in, k, k)`; `bias`: `(C_out,)`. `H` and `W` may differ; `k` may be even.
- Zero padding of `padding` pixels on all four sides (`F.pad` is allowed), then a window every `stride` pixels.
- Output shape `(N, C_out, H_out, W_out)` with `H_out = (H + 2·padding - k) // stride + 1` (and the same for `W`).
- The output has the **same dtype as `x`**: the test works in `float64` and compares with a tolerance of `1e-10`.
- Do not call `F.conv2d`, `torch.conv2d` or an `nn.Conv2d` layer: the test switches them off while your function runs.

Like PyTorch, compute a cross-correlation (do not flip the kernel). Use only torch; do not import scikit-learn, SciPy or pandas (M1).

## Example

```python
x = torch.arange(16.0).reshape(1, 1, 4, 4)                     # 0..15, row by row
w = torch.ones(2, 1, 2, 2); w[1] = -1                          # filter 0 sums a 2x2 window, filter 1 is its negative
b = torch.tensor([0.0, 100.0])
conv2d_naive(x, w, b, padding=0, stride=2)
# tensor([[[[ 10.,  18.],
#           [ 42.,  50.]],
#          [[ 90.,  82.],
#           [ 58.,  50.]]]])
```

The top-left window holds 0, 1, 4, 5: filter 0 gives 10, filter 1 gives `-10 + 100 = 90`.
