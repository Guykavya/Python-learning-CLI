# Broadcasting without loops

Chapter section 1.4. Broadcasting compares shapes from the right and stretches every dimension of size 1. With `keepdim=True` a
reduction keeps the reduced dimension as size 1, so the result lines up with the original tensor.

Write two functions, **without Python loops over the elements**:

1. `standardise(x, dim)`: subtract the mean along `dim` and divide by the standard deviation along `dim`, where the standard deviation
   is the **population** one, `sqrt(mean((x - mean)**2))` (divide by `n`, not `n - 1`). Return a tensor with the shape of `x`.
   Do not change `x`.
2. `pairwise_sq_dists(a, b)`: `a` has shape `(n, d)` and `b` has shape `(m, d)`. Return the `(n, m)` tensor whose entry `[i, j]` is
   the squared Euclidean distance `sum_k (a[i, k] - b[j, k])**2`.

Inputs are float tensors; the tests never give a constant row or column to `standardise`.

## Example

```python
x = torch.tensor([[1.0, 2.0], [3.0, 6.0]])
standardise(x, 0)          # tensor([[-1., -1.], [ 1.,  1.]])   each column: mean 2 / 4, population std 1 / 2
standardise(x, 1)          # tensor([[-1.,  1.], [-1.,  1.]])   each row

a = torch.tensor([[0.0, 0.0], [1.0, 1.0]])
b = torch.tensor([[1.0, 0.0], [3.0, 4.0], [0.0, 0.0]])
pairwise_sq_dists(a, b)    # tensor([[ 1., 25.,  0.],
                           #         [ 1., 13.,  2.]])
```
