# Huber against MSE on an outlier

Chapter section 4.5. The mean squared error `½ e²` (with `e = pred − y`) lets one huge error dominate the loss **and** the gradient:
its gradient `e` grows without limit. The Huber loss is quadratic for small errors and linear for large ones:

```text
huber(e) = ½ e²                 if |e| ≤ δ
         = δ (|e| − ½ δ)        if |e| > δ
```

The two pieces meet smoothly at `|e| = δ` (same value `½ δ²`, same slope `δ`).

Write two functions (NumPy, 1-D arrays `pred` and `y` of length `N`):

- `huber(pred, y, delta=1.0)` → the **mean** Huber loss over the `N` errors, as a Python `float`.
- `huber_grad(pred, y, delta=1.0)` → the gradient of that mean loss with respect to `pred`, an array of shape `(N,)`.

The tests check the gradient by finite differences, and show that with one outlier of 100 every entry of the Huber gradient stays
within `δ / N`, while the MSE gradient (`e / N`) at the outlier is 100 times bigger.

## Example

```text
errors = [0.1, -0.3, 0.2, 0.0, 8.0]      (pred = errors, y = 0, delta = 1)
huber      ->  (0.005 + 0.045 + 0.02 + 0 + 7.5) / 5 = 1.514        (the chapter's number)
huber_grad ->  [0.1, -0.3, 0.2, 0.0, 1.0] / 5 = [0.02, -0.06, 0.04, 0.0, 0.2]
```
