# Stable softmax

Chapter section 3.4. Softmax turns a vector of scores `z` into probabilities: `softmax(z)_i = e^(z_i) / Σ_j e^(z_j)`. Computed
directly, `e^1000` overflows to `inf` and the result is `nan`. Subtracting the largest score first changes nothing mathematically
(the factor `e^(−max)` cancels) and keeps every exponent `≤ 0`.

Write `softmax(z)`:

- `z` is a 1-D array (one score vector) or a 2-D array of shape `(N, C)` (one score vector **per row**).
- Work along the **last axis**: each row of a 2-D input sums to 1 on its own.
- Return a float array of the same shape. Do not change `z`.

## Example

```text
softmax(np.array([0.0, np.log(3.0)]))       ->  [0.25, 0.75]
softmax(np.array([1000.0, 1001.0]))         ->  [0.2689, 0.7311]          (no nan)
softmax(np.array([[1.0, 2.0, 3.0],
                  [1000.0, 1001.0, 1002.0]]))  ->  both rows [0.0900, 0.2447, 0.6652]
```
