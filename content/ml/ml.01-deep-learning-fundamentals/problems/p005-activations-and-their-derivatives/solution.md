## Approach

Write each function with NumPy so it works on any shape. The derivatives come from calculus: `σ' = σ(1 − σ)`, `tanh' = 1 − tanh²`,
and the ReLU family is piecewise linear (slope 1 or 0, or 1 or α). The only trap is overflow in the sigmoid: `exp(−z)` for `z = −1000`
is `exp(1000)`, which is `inf`. Splitting by sign keeps every `exp` argument `≤ 0`.

## Code

```python
import numpy as np


def sigmoid(z):
    z = np.asarray(z, dtype=float)
    out = np.empty_like(z)
    pos = z >= 0
    out[pos] = 1 / (1 + np.exp(-z[pos]))
    ez = np.exp(z[~pos])
    out[~pos] = ez / (1 + ez)
    return out


def d_sigmoid(z):
    s = sigmoid(z)
    return s * (1 - s)


def tanh(z):
    return np.tanh(np.asarray(z, dtype=float))


def d_tanh(z):
    return 1 - tanh(z) ** 2


def relu(z):
    return np.maximum(np.asarray(z, dtype=float), 0.0)


def d_relu(z):
    return (np.asarray(z) > 0).astype(float)


def leaky_relu(z, alpha=0.01):
    z = np.asarray(z, dtype=float)
    return np.where(z > 0, z, alpha * z)


def d_leaky_relu(z, alpha=0.01):
    z = np.asarray(z, dtype=float)
    return np.where(z > 0, 1.0, alpha)
```

## Cost

`O(n)` for `n` elements, all vectorised.

## Another way

`sigmoid(z) = 0.5 * (1 + tanh(z / 2))` is an identity that needs no masks and never overflows, because `np.tanh` is stable for
any input. It is slightly slower but a neat one-liner; `scipy.special.expit` is the library version.
