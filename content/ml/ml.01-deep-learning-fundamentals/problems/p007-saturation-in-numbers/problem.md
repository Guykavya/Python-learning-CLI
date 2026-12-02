# Saturation in numbers

Chapter sections 3.1 and 3.2. Backpropagation multiplies the local derivatives of the activations layer after layer. When every
factor is small, the product **vanishes**. Here you compute the factors by hand.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first; use a calculator for
`e^(−z)`.

```python
import math


def sigmoid(z):
    return 1 / (1 + math.exp(-z))


def d_sigmoid(z):
    s = sigmoid(z)
    return s * (1 - s)


for z in [0, 2, 5, 10]:
    print(f"z = {z}: sigmoid {sigmoid(z):.4f}, derivative {d_sigmoid(z):.4f}")

factor = 1.0
for layer in range(1, 6):
    factor = factor * d_sigmoid(2)
    print(f"sigmoid, {layer} layer(s) at z = 2: {factor:.2e}")
print(f"ReLU, 5 layer(s) at z = 2: {1.0 ** 5:.2e}")
```

Formatting reminders: `:.4f` rounds to 4 decimals (`0.99996` prints as `1.0000`). `:.2e` writes 3 significant digits in scientific
notation: `0.0123` prints as `1.23e-02`, `1.0` as `1.00e+00`.

Useful values: `e^(−2) = 0.135335`, `e^(−5) = 0.0067379`, `e^(−10) = 0.0000453999`.

## Example

For `z = 1` the first loop would print `z = 1: sigmoid 0.7311, derivative 0.1966`.

## After you answer

- The first layers of a 5-layer sigmoid network at `z = 2` get a gradient about how many times smaller than the last layer?
- Why does the ReLU line not shrink? What would shrink a ReLU network's gradient instead (section 9)?
