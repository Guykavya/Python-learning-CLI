# Backpropagate a 2-2-1 network by hand

Chapter sections 6.1 and 6.2. This is the chapter's tiny network with **new weights**: 2 inputs, 2 tanh hidden units, 1 linear output,
squared-error loss `L = ½ (z2 − y)²`, one example. Work the forward pass and then the backward pass **by hand** (a calculator is fine),
and write **every line the program prints**, in order, in `answer.txt`. Do not run it first.

```python
import numpy as np

x = np.array([[1.0, 0.5]]); y = np.array([[1.0]])
W1 = np.array([[0.4, -0.3], [0.2, 0.6]]); b1 = np.array([0.0, 0.1])
W2 = np.array([[1.0], [-2.0]]); b2 = np.array([0.5])

def show(name, arr):
    print(name, "=", " ".join(f"{v:.4f}" for v in np.ravel(arr)))

z1 = x @ W1 + b1
a1 = np.tanh(z1)
z2 = a1 @ W2 + b2
loss = 0.5 * ((z2 - y) ** 2).sum()
for name, val in [("z1", z1), ("a1", a1), ("z2", z2), ("loss", loss)]:
    show(name, val)

dz2 = z2 - y
dW2 = a1.T @ dz2
db2 = dz2.sum(0)
da1 = dz2 @ W2.T
dz1 = da1 * (1 - a1 ** 2)
dW1 = x.T @ dz1
db1 = dz1.sum(0)
for name, val in [("dz2", dz2), ("dW2", dW2), ("db2", db2), ("da1", da1), ("dz1", dz1), ("dW1", dW1), ("db1", db1)]:
    show(name, val)
```

Facts you will need:

- `tanh(0.5) = 0.462117` and `tanh(0.1) = 0.099668` (to 6 places). Keep 6 places in your working and round only when you write a line.
- `np.ravel` reads a matrix **row by row**: `dW1` prints `dW1[0,0] dW1[0,1] dW1[1,0] dW1[1,1]`. Row `i` of `dW1` belongs to input `x[i]`,
  column `j` to hidden unit `j`.
- `W1[i, j]` connects input `i` to hidden unit `j`, so `z1[j] = x[0]·W1[0, j] + x[1]·W1[1, j] + b1[j]`.

## Example

The first line is `z1 = 0.5000 0.1000` (for unit 0: `1.0·0.4 + 0.5·0.2 + 0.0 = 0.5`). Your file has 11 lines.

## After you answer

- Which parameter gradients would change sign if the target were `y = 0` instead of `1`?
- Hidden unit 1 has an outgoing weight of −2. Why is its `dz1` positive while unit 0's is negative?

<details><summary>Answer</summary>

All of them: with `y = 0`, `dz2 = 0.7628` is positive, and every gradient above is `dz2` times numbers that do not depend on `y`.
Unit 1's signal reaches the output through `W2[1] = −2`, so `da1[1] = dz2 · (−2)`: the minus of the weight flips the minus of `dz2`.
Raising unit 1's activation would lower `z2`, which is already too low, so the gradient says "make unit 1 smaller".

</details>
