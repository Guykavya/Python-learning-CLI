# Affine quantisation by hand

Chapter section 3.1. **Affine** quantisation stores `uint8` integers from 0 to 255 and a **zero point**: the integer that means the real
value 0.0. It spends all 256 codes on the range between the minimum and the maximum, which helps when the data is not centred on 0
(for example the output of a ReLU, which is never negative).

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first. Useful facts:
`3 / 255 = 0.011765`, `1 / 0.011765 = 85`, `3 / 127 = 0.023622`. Scales print with 6 decimals, other values with 4.

```python
import numpy as np


def quant_symmetric(v):
    scale = np.abs(v).max() / 127
    return np.round(v / scale).astype(int), scale


def quant_affine(v):
    scale = (v.max() - v.min()) / 255
    zero_point = int(round(-v.min() / scale))
    q = np.clip(np.round(v / scale) + zero_point, 0, 255).astype(int)
    return q, scale, zero_point


a = np.array([0.0, 0.6, 1.2, 3.0])
qs, ss = quant_symmetric(a)
qa, sa, za = quant_affine(a)
print(f"symmetric scale {ss:.6f}")
print("symmetric integers", qs.tolist())
print("symmetric back", " ".join(f"{x:.4f}" for x in qs * ss))
print(f"affine scale {sa:.6f} zero point {za}")
print("affine integers", qa.tolist())
print("affine back", " ".join(f"{x:.4f}" for x in (qa - za) * sa))

b = np.array([-1.0, 0.0, 0.4, 2.0])
qb, sb, zb = quant_affine(b)
print(f"affine scale {sb:.6f} zero point {zb}")
print("affine integers", qb.tolist())
print("affine back", " ".join(f"{x:.4f}" for x in (qb - zb) * sb))
print(f"scale ratio {ss / sa:.2f}")
```

## Example

For `v = [0.0, 1.0]` the affine scale is `1 / 255 = 0.003922`, the zero point is `0` (the minimum is already 0), and the integers are
`[0, 255]`.

## After you answer

For the non-negative array `a`, how many integers does the symmetric version use (it never produces a negative integer, because there is
no negative value)? What does that cost, and what does the last line tell you about the step sizes?
