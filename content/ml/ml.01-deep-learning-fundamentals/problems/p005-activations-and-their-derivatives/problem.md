# Activations and their derivatives

Chapter sections 3.1 and 3.5. Backpropagation multiplies by the **derivative** of each activation, so the derivative matters as much
as the function. Write eight element-wise functions. Each takes a NumPy array `z` of any shape (ints allowed) and returns a float
array of the same shape.

| Function | Formula | Derivative function |
|---|---|---|
| `sigmoid(z)` | `1 / (1 + e^(−z))` | `d_sigmoid(z)` = `s·(1 − s)` with `s = sigmoid(z)` |
| `tanh(z)` | `(e^z − e^(−z)) / (e^z + e^(−z))` (you may use `np.tanh`) | `d_tanh(z)` = `1 − tanh(z)²` |
| `relu(z)` | `max(0, z)` | `d_relu(z)` = 1 where `z > 0`, else 0 |
| `leaky_relu(z, alpha=0.01)` | `z` where `z > 0`, else `alpha·z` | `d_leaky_relu(z, alpha=0.01)` = 1 where `z > 0`, else `alpha` |

At exactly `z = 0` use the "else" branch (the chapter's convention, also PyTorch's).

**Stability:** `sigmoid(-1000)` must not overflow. The tests run it under `np.errstate(over="raise")`, so `np.exp(1000)` anywhere
raises `FloatingPointError`. The chapter's trick: use `1/(1+e^(−z))` where `z ≥ 0` and `e^z/(1+e^z)` where `z < 0`.

Every derivative is checked against central finite differences `(f(z+ε) − f(z−ε)) / 2ε` at 50 points in `[−6, 6]`
(none of them at 0).

## Example

```text
sigmoid(np.array([0.0, 2.0]))       ->  [0.5, 0.8808]
d_sigmoid(np.array([0.0]))          ->  [0.25]
leaky_relu(np.array([-2.0, 3.0]))   ->  [-0.02, 3.0]
d_relu(np.array([-1.0, 0.0, 2.0]))  ->  [0.0, 0.0, 1.0]
sigmoid(np.array([-1000.0, 1000.0])) -> [0.0, 1.0]     (no overflow warning)
```
