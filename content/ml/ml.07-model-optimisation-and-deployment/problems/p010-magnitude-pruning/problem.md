# Magnitude pruning

Chapter section 4.1. **Pruning** removes the weights that matter least. The simplest rule is **magnitude pruning**: set the weights with
the smallest absolute value to zero.

Write (NumPy only):

- `prune_by_magnitude(weights, fraction)`: return a **copy** of `weights` (any shape) in which the `k = int(size * fraction)` entries with
  the smallest absolute value are set to 0.0 (the rest keep their value and sign). The ranking is **global** over the whole array. When
  magnitudes tie, the entry with the lower flat index is pruned first (use a **stable** sort of `np.abs`). Raise `ValueError` if
  `fraction` is not in `[0, 1)`.
- `sparsity(weights)`: the fraction of entries that are exactly `0`.

The input must not be modified.

## Example

```python
w = np.array([0.5, -0.1, 0.9, -0.3, 0.05, 0.7])
prune_by_magnitude(w, 0.5)      # array([0.5, 0. , 0.9, 0. , 0. , 0.7])   k = 3
sparsity(prune_by_magnitude(w, 0.5))    # 0.5
```
