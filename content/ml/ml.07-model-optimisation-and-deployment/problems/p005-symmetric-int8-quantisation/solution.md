## Approach

The scale is the **step** between two neighbouring integers measured in the original units. Choosing `peak / qmax` makes the largest
magnitude land exactly on `qmax` and uses the whole integer range with no wasted codes. Rounding to the nearest integer then makes the
error of each value at most half a step. The zero-peak case needs a harmless scale, because `0 / 0` would produce `nan`.

## Code

```python
import numpy as np


def quantise_symmetric(values, bits=8):
    """Map floats to integers in [-qmax, qmax] with ONE scale. Returns (int8 array, scale)."""
    values = np.asarray(values)
    qmax = 2 ** (bits - 1) - 1
    peak = float(np.abs(values).max()) if values.size else 0.0
    scale = peak / qmax if peak > 0 else 1.0
    q = np.clip(np.round(values / scale), -qmax, qmax).astype(np.int8)
    return q, scale


def dequantise(q, scale):
    """Integers back to float32."""
    return q.astype(np.float32) * np.float32(scale)
```

## Complexity

`O(n)` time and memory; one pass for the peak, one for the rounding.

## Another way

**Per-row** scales (one scale per row of a weight matrix, section 3.2) shrink the error when rows have very different sizes. **Affine**
quantisation (problem 7) adds a zero point and wins when the data is not centred on 0.
