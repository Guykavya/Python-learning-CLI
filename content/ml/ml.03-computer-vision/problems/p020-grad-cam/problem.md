# Grad-CAM

Chapter sections 7.2 and 7.3. Grad-CAM answers "which part of the image made the network say class `c`?". For a model split into
`features` (convolutions, output `A` of shape `(1, K, h, w)`) and `head` (the rest, giving class scores):

1. the gradient of the class score `score_c` with respect to `A`, averaged over the `h x w` positions, gives one **weight** `w_k` per
   channel;
2. the heat map is `ReLU( Σ_k w_k · A_k )`, shape `(h, w)`;
3. for comparison between images it is divided by its maximum (if the maximum is 0, the all-zero map is returned as it is).

Write `grad_cam(model, x, c=None)` in `solution.py`:

- `model` has attributes `features` and `head`, and `model(x) == model.head(model.features(x))`. `x` is one image, `(1, C, H, W)`.
- Put the model in eval mode. If `c` is `None`, use the predicted class (the largest score).
- Return `(cam, c, weights)`: `cam` a `(h, w)` tensor with values in `[0, 1]` (maximum exactly 1 unless all zero), `c` an `int`,
  `weights` the `(K,)` channel weights. None of them may require grad.
- Leave no gradients on the model's parameters (use `torch.autograd.grad`, or zero them afterwards with `model.zero_grad()`).

**What the test checks.** Exact values on a hand-built model whose head is `Flatten → Linear` (so the gradient differs from position to
position), the normalisation and the all-zero case, eval mode, and then a **synthetic task whose answer is known**: 8x8 noise images that
contain either a bright 2x2 **square** (class 1) or a bright 1x4 **bar** (class 0), each inside one random quadrant. The test trains a
small CNN on it (150 Adam steps) and computes your Grad-CAM for class 1 on every square image of a fresh test set: the peak of the `4x4`
heat map must lie in the quadrant that holds the square for at least **80%** of them, on three seeds. (The reference implementation hit
98.9% to 100% on seeds 0, 1 and 2 while the problem was written.)

Use only torch (no scikit-learn, SciPy or pandas, M1).

## Example

```python
cam, c, w = grad_cam(model, x)          # model.features(x) has shape (1, 16, 4, 4)
cam.shape                               # torch.Size([4, 4])
float(cam.max()), float(cam.min()) >= 0 # (1.0, True)
w.shape                                 # torch.Size([16])
```

For a head of global average pooling + `Linear`, `w` equals the row `W[c]` of the linear layer divided by `h·w` (section 7.2): a quick
check of your code.
