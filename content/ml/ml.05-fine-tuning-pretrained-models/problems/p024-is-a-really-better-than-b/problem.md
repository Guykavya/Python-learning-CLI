# Is A really better than B?

Chapter section 7.2. Two models evaluated on the **same** test examples are compared by their per-example correctness. A **paired
bootstrap** resamples the test examples (the same resampled indices for both models) and recomputes the accuracy difference each
time; the 2.5th and 97.5th percentiles of those differences form a 95% interval.

Write `paired(pa, pb, y, n_boot=2000, seed=0)` (NumPy) returning a dictionary:

- `"diff"`: accuracy of A minus accuracy of B (a Python `float`);
- `"only_A"`, `"only_B"`: the number of examples A gets right and B wrong, and the reverse (`int`);
- `"ci"`: a tuple `(low, high)` of floats: with `rng = np.random.default_rng(seed)`, draw `idx = rng.integers(0, n, (n_boot, n))`
  (each row is one bootstrap sample of `n` examples), compute A's and B's accuracy on each row, and take the 2.5th and 97.5th
  percentiles of the differences.

The tests check: identical models give `diff` 0 and the interval `(0.0, 0.0)`; a clearly better model has a lower bound above 0; the
interval contains `diff`; the same seed gives the same interval; and the interval agrees (within 0.015) with an independent bootstrap
of 4,000 samples. No torch here.

## Example

```python
y  = np.array([1, 0, 1, 1, 0, 1, 0, 0])
pa = np.array([1, 0, 1, 1, 0, 1, 1, 0])          # 7 of 8 right
pb = np.array([1, 1, 0, 1, 0, 1, 1, 0])          # 5 of 8 right
r = paired(pa, pb, y)
r["diff"], r["only_A"], r["only_B"]              # (0.25, 2, 0)
```
