# A convolution by hand

Chapter section 9.2. A convolutional layer slides a small kernel over the image and computes, at every position, the sum of the
element-wise product of the kernel and the patch under it. Strictly this is a **cross-correlation**: the kernel is **not** flipped
(a mathematician's convolution flips it). PyTorch's `F.conv2d` does cross-correlation, and so must you.

Write `conv2d_naive(img, kernel)`:

- `img` is a float tensor `(H, W)`, `kernel` a float tensor `(kh, kw)` (not necessarily square), with `kh <= H` and `kw <= W`.
- No padding, stride 1 ("valid"): the output is `(H - kh + 1, W - kw + 1)` and
  `out[i, j] = sum(img[i:i+kh, j:j+kw] * kernel)`.
- Do not call `F.conv2d` (the test switches it off); loops over output positions are fine here.

## Example

```python
step = torch.zeros(6, 6); step[:, 3:] = 1                # dark left half, bright right half
edge = torch.tensor([[-1.0, 0.0, 1.0]] * 3)              # a vertical-edge detector
conv2d_naive(step, edge)
# tensor([[0., 3., 3., 0.],
#         [0., 3., 3., 0.],
#         [0., 3., 3., 0.],
#         [0., 3., 3., 0.]])     the edge between columns 2 and 3 lights up
```

With a flipped kernel the 3s would become -3s: that is how the test tells convolution from cross-correlation.
