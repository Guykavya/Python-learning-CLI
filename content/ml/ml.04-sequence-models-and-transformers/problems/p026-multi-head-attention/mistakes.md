- **`x.view(B, h, T, d)`** directly: runs without error but scrambles time and features; the comparison with the per-head computation
  fails.
- **`view` after `transpose` without `.contiguous()`**: "view size is not compatible with input tensor's size and stride".
- **Dividing by `√C`** instead of `√d`: each head's scores are scaled too much.
- **Merging with `view(B, T, C)` on a `(B, h, T, d)` tensor**: heads and time are mixed; transpose back first.
- **Using `nn.MultiheadAttention`'s mask convention** (`True` = forbidden) with `masked_fill(~mask, ...)`: the mask is inverted.
