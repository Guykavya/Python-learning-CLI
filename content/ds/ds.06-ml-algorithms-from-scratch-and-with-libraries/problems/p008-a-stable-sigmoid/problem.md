# A stable sigmoid

Chapter section 3.1. The sigmoid `σ(z) = 1 / (1 + e^(−z))` turns a score into a probability. Written naively, `np.exp(-z)` overflows for
`z = −1000` (e^1000 is far beyond the largest float), NumPy warns, and in stricter settings it raises.

Write `sigmoid(z)` **without** `scipy.special.expit`:

- It accepts a scalar or an array of any shape and returns floats of the same shape.
- It never computes `exp` of a large positive number. Use `1 / (1 + e^(−z))` where `z ≥ 0` and the equal form `e^z / (1 + e^z)` where `z < 0`.
- The tests run it inside `np.errstate(over="raise", invalid="raise")`, so any overflow fails the test.

Careful: `np.where(z >= 0, formula_a, formula_b)` computes **both** formulas for every element before choosing, so it still overflows.

## Example

```text
sigmoid(0)                      -> 0.5
sigmoid(np.array([-1000, 1000])) -> [0.0, 1.0]      (no warning)
sigmoid(-z) == 1 - sigmoid(z)    (symmetry)
```
