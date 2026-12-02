# Find the support vectors

Chapter section 9.3. Only the points **on or inside** the margin decide where a soft-margin SVM puts its street: the support vectors.
Every other point could move (without crossing into the street) and the answer would not change.

Write:

- `support_vectors(w, b, X, y, tol=1e-3)`: the sorted indices of the points with `y·(w·x + b) ≤ 1 + tol` (labels 0/1 or −1/+1; convert
  with `np.where(y > 0, 1, -1)`).
- `margin_width(w)`: `2 / ‖w‖`, the width of the street.

The tests take `w` and `b` from `SVC(kernel="linear", C=0.5, tol=1e-8)` and require the same set of indices as `SVC.support_`.

## Example

```text
w = [1, 0], b = 0, X = [[2, 0], [1, 0], [0.5, 0], [-3, 0]], y = [1, 1, 1, 0]
margins 2, 1, 0.5, 3   ->   support vectors [1, 2]; margin_width = 2.0
```
