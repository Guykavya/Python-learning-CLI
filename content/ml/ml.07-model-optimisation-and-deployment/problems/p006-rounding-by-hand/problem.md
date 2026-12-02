# Rounding by hand

Chapter section 3.2. Symmetric quantisation divides by a scale, rounds, and multiplies back. Do it on paper once and you will never
forget where the error comes from.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first. Facts you may use:
`2.54 / 127 = 0.02` exactly, `2.54 / 7 = 0.362857...`, `1 / 0.362857 = 2.7559`, `0.3 / 0.362857 = 0.8268`, `0.5 / 0.362857 = 1.3780`.
All numbers print with 4 decimals; the integers print as a Python list.

```python
import numpy as np


def quantise(values, bits):
    qmax = 2 ** (bits - 1) - 1
    scale = np.abs(values).max() / qmax
    q = np.round(values / scale).astype(int)
    return q, scale


values = np.array([-1.0, 0.3, 0.5, 2.54])
for bits in (8, 4):
    q, scale = quantise(values, bits)
    back = q * scale
    print(f"bits {bits} scale {scale:.4f}")
    print("integers", q.tolist())
    print("back", " ".join(f"{b:.4f}" for b in back))
    print(f"max error {np.abs(back - values).max():.4f}")
```

## Example

For `values = [1.0, 0.4]` with 4 bits: `qmax = 7`, `scale = 1/7 = 0.1429`, `q = [7, 3]` (0.4 / 0.1429 = 2.8, rounded to 3), and
`back = [1.0000, 0.4286]`.

## After you answer

At which bit width is the largest error, and is it bigger or smaller than half a step (`scale / 2`)? Which of the four values has no error
at all, and why?
