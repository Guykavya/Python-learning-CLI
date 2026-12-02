# Hidden units that are copies

Chapter section 9.1. If every hidden unit starts with the same weights, every unit computes the same output and gets the same
gradient, so the units stay identical for ever: a layer of 16 units behaves like one. Write a detector for it.

Write `hidden_copies(W, b=None, tol=1e-9)`:

- `W` has shape `(inputs, hidden units)`: **column** `j` holds the incoming weights of hidden unit `j`. If `b` (one bias per unit) is
  given, the bias is part of the unit: two units are the same only if their columns **and** their biases match.
- Two units are copies if the largest absolute difference between them is `≤ tol`.
- Return the **number of units that are a copy of at least one other unit** (an `int`). A unit is never a copy of itself.
- `W` that is not 2-D raises `ValueError`.

## Example

```text
a, b, c = [1.0, 2.0], [0.5, -1.0], [3.0, 3.0]
W = np.array([a, b, a, c, b]).T          # columns a, b, a, c, b
hidden_copies(W)                          -> 4     (both a's and both b's; c is unique)
hidden_copies(np.full((4, 6), 0.1))       -> 6
```

The tests then train a 2-16-2 tanh network on two-class data (200 SGD steps) from a constant initialisation (every weight 0.1): all 16
hidden units are still copies afterwards. From a He initialisation, none are.
