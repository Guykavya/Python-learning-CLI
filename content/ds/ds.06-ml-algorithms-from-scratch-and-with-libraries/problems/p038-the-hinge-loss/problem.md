# The hinge loss

Chapter section 9.1. With labels `y ∈ {−1, +1}` and score `f(x) = w·x + b`, the soft-margin SVM pays the **hinge loss**
`max(0, 1 − y·f(x))` per point:

- 0 for a point on the correct side **beyond** the margin (`y·f(x) ≥ 1`);
- between 0 and 1 for a point inside the street on the correct side;
- more than 1 for a point on the wrong side.

Write:

- `hinge(w, b, X, y)`: the array of per-point losses. If `y` contains anything other than −1 and +1, raise `ValueError` (a 0/1 label
  silently gives wrong losses).
- `svm_objective(w, b, X, y, C)`: `½‖w‖² + C · Σ hinge`.

## Example

```text
w = [1, 0], b = 0, X = [[2, 0], [0.5, 0], [-1, 0]], y = [1, 1, 1]
scores 2, 0.5, -1   ->   hinge [0.0, 0.5, 2.0]
svm_objective(..., C=1) = 0.5 + 2.5 = 3.0
```
