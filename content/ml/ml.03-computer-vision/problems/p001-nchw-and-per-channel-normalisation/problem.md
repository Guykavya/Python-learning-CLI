# NCHW and per-channel normalisation

Chapter sections 1.1 and 1.2. Image libraries give you **channels last**, `(H, W, C)` of `uint8` values 0..255; PyTorch layers want
**channels first**, `(N, C, H, W)` of small floats. Then each channel is standardised with a mean and standard deviation that come from
the **training images only**.

Write four functions in `solution.py`:

- `to_nchw(batch)`: `batch` is a `torch.uint8` tensor of shape `(N, H, W, C)`. Return a `float32` tensor of shape `(N, C, H, W)` with
  values in `[0, 1]` (divide by 255). Pixel `batch[n, h, w, c]` must end up at `[n, c, h, w]`.
- `channel_stats(x)`: `x` is a float tensor `(N, C, H, W)`. Return `(mean, std)`, two tensors of shape `(C,)`: the mean and the
  **population** standard deviation (divide by the number of values, `correction=0`) of each channel over all images and all pixels.
- `normalise(x, mean, std)`: return `(x - mean) / std` channel by channel, same shape as `x`. Do not change `x` in place.
- `prepare(train_u8, val_u8)`: both are `uint8` `(N, H, W, C)` batches. Convert both with `to_nchw`, compute the statistics from the
  **training batch only**, normalise both with them, and return `(train_x, val_x, mean, std)`.

Use only torch (NumPy is fine). Do not import scikit-learn, SciPy or pandas (track note M1: next to torch they push
the test past the 1 GiB memory cap).

## Example

```python
batch = torch.tensor([[[[0, 255, 51]], [[102, 0, 255]]]], dtype=torch.uint8)   # N=1, H=2, W=1, C=3
x = to_nchw(batch)
x.shape                  # torch.Size([1, 3, 2, 1])
x[0, :, :, 0]            # tensor([[0.0000, 0.4000], [1.0000, 0.0000], [0.2000, 1.0000]])
mean, std = channel_stats(x)
mean                     # tensor([0.2000, 0.5000, 0.6000])
std                      # tensor([0.2000, 0.5000, 0.4000])
normalise(x, mean, std)[0, :, :, 0]   # tensor([[-1.0000, 1.0000], [1.0000, -1.0000], [-1.0000, 1.0000]])
```

After `prepare`, the training images have per-channel mean 0 and standard deviation 1. The validation images do **not** (their mean
is near, but not exactly, 0): that is correct, because they were normalised with the training statistics.
