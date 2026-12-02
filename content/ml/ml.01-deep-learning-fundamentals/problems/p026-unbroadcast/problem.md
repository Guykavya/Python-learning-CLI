# `unbroadcast`

Chapter section 7.4. When NumPy adds a bias of shape `(3,)` to a matrix of shape `(4, 3)`, it silently copies the bias to all 4 rows.
In the backward pass each copy sends back its own gradient, and they must be **summed** back into the original shape: the reverse of
broadcasting. Write

```python
def unbroadcast(grad, shape): ...
```

- `grad` is the gradient of the broadcast result (a NumPy array); `shape` is the shape the input had before broadcasting (a tuple,
  possibly `()` for a scalar).
- Return an array with exactly `shape`, where every input entry receives the **sum** of the gradients of all its copies.

NumPy's broadcasting rules, which you must undo:

1. If the input had **fewer dimensions**, NumPy added axes of size 1 on the **left**. Sum those leading axes away.
2. Where the input had size **1** on an axis and the result has more, the input was copied along it. Sum that axis, **keeping** it
   (`keepdims=True`), so the size-1 axis stays.

| `grad.shape` | `shape` | what to do |
|---|---|---|
| `(4, 3)` | `(3,)` | sum axis 0 |
| `(4, 3)` | `(1, 3)` | sum axis 0, keep it |
| `(4, 3)` | `()` | sum everything |
| `(2, 1, 3)` | `(1, 3)` | sum the leading axis; the rest already fits |
| `(2, 5, 3)` | `(5, 1)` | sum the leading axis, then axis 1 keeping it |
| `(4, 3)` | `(4, 3)` | nothing |

The test also uses your function inside a small `Tensor` engine (the chapter's `+`, `*` and `sum`) and checks the gradients of
broadcast expressions with finite differences.

## Example

```text
g = np.arange(12.0).reshape(4, 3)
unbroadcast(g, (3,))      ->  array([18., 22., 26.])
unbroadcast(g, (1, 3))    ->  array([[18., 22., 26.]])
unbroadcast(g, ())        ->  66.0  (an array or NumPy scalar of shape ())
unbroadcast(g, (4, 1))    ->  array([[ 3.], [12.], [21.], [30.]])
```
