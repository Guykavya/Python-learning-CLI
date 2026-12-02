# From uint8 pixels to a float batch

Chapter sections 1.1–1.3 and 1.5. The 8×8 digits arrive as a NumPy array `X` of type `uint8`, shape `(N, 64)`, with pixel values
from 0 to 16. A convolutional network wants something else: a **float32** tensor of shape `(N, C, H, W)` = `(N, 1, 8, 8)`
(one channel, batch first) with values in `[0, 1]`.

Write `to_batch(X)`:

- `X` is a NumPy `uint8` array of shape `(N, 64)`, values 0–16.
- Return a `torch.float32` tensor of shape `(N, 1, 8, 8)`, every value divided by 16 (so 16 becomes 1.0).
- Row `i` of `X` becomes image `i`; the 64 numbers fill the 8×8 grid row by row (pixel `k` goes to row `k // 8`, column `k % 8`).
- Do **not** change `X` (the caller still needs the raw data).

Use torch and NumPy only (no pandas, no sklearn: with torch they exceed the course's memory cap).

## Example

```python
X = np.zeros((2, 64), dtype=np.uint8)
X[0, 0] = 16; X[0, 9] = 8; X[1, 63] = 4
b = to_batch(X)
b.shape, b.dtype            # (torch.Size([2, 1, 8, 8]), torch.float32)
b[0, 0, 0, 0].item()        # 1.0   (16 / 16)
b[0, 0, 1, 1].item()        # 0.5   (pixel 9 is row 1, column 1)
b[1, 0, 7, 7].item()        # 0.25
```
