## Hint 1

`sorted(norms, key=norms.get)` sorts the **keys** (the `C` values) by their norms. If bigger `C` always means bigger weights, the sorted keys
are simply the `C` values in increasing order.

## Hint 2

For `C = 0.01` and the first feature: `Σ x_i (0.5 − y_i) = (−2)(0.5) + (−1)(0.5) + (1)(−0.5) + (2)(−0.5) = −3`, so `w₁ ≈ 0.03`, and the
second feature contributes almost nothing. For the line about `1e6` against `100`: the norm grows like `log C`, and from `C = 100` to
`C = 10⁶` `log C` triples.
