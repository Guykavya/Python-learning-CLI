# One neuron by hand

Chapter section 2.1. A neuron computes `z = w · x + b` and then `a = φ(z)`. Here `φ` is ReLU, `max(0, z)`.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first.

```python
import numpy as np

w = np.array([0.5, -1.0])
b = 0.25
X = np.array([[1.0, 2.0],
              [2.0, 0.5],
              [-2.0, -1.0]])

z = X @ w + b
a = np.maximum(z, 0.0)
for i in range(len(X)):
    print(f"row {i}: z = {z[i]:.3f}, relu(z) = {a[i]:.3f}")
print(f"active on {int((a > 0).sum())} of {len(X)} rows")
print(f"mean output: {a.mean():.3f}")
```

`X @ w` with `X` of shape `(3, 2)` and `w` of shape `(2,)` gives one number per row: row `i` is `X[i, 0]*w[0] + X[i, 1]*w[1]`.

## Example

For a row `[4.0, 1.0]` the line would be `row 0: z = 1.250, relu(z) = 1.250` (`4·0.5 − 1·1 + 0.25 = 1.25`).

## After you answer

- Which input direction makes this neuron fire most strongly?
- If `b` were `−10`, how many rows would be active? What is such a unit called (section 3.3)?
