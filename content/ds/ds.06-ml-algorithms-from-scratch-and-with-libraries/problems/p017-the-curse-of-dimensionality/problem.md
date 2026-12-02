# The curse of dimensionality

Chapter section 4.5. In many dimensions all distances become alike. Measure it.

Write `distance_contrast(d, n, seed)`:

1. `P = np.random.default_rng(seed).random((n, d))`: `n` points uniform in the unit cube.
2. Compute the Euclidean distances from `P[0]` to every other point `P[1:]`.
3. Return the **relative contrast** `(max − min) / min` as a float.

Then write `contrast_table(dims, n, seed)` that returns a list of `(d, contrast)` tuples, one per `d` in `dims`, in the same order.

A large contrast means the nearest point is much closer than the farthest one ("nearest" means something). A contrast near 0 means every
point is about equally far away.

## Example

Measured while writing this problem with `n = 300`, seed 0:

```text
d = 2: about 57      d = 10: about 2.2      d = 100: about 0.43      d = 1000: about 0.10
```
