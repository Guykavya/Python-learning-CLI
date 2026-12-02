# A stratified subset

Chapter sections 1.3 and 9.2. To train on "1,000 reviews" you need a subset with the **same class shares** as the full data, chosen
**reproducibly**. Taking the first 1,000 rows of a file sorted by label gives one class only (chapter 5.3).

Write `stratified_subset(y, n, seed)` (NumPy) that returns **sorted** indices into `y`:

- for each class `c` (in sorted order) with `n_c` examples among `len(y)`, choose `k_c = min(n_c, max(1, round(n * n_c / len(y))))`
  distinct indices of that class at random with `rng = np.random.default_rng(seed)`;
- so the share of each class differs from its share in `y` by at most one example, and every class is present;
- the same `seed` gives the same indices;
- raise `ValueError` if `n` is larger than `len(y)` or smaller than 1.

The total can differ from `n` by rounding (that is why the chapter's docstring says "about n").

## Example

```python
y = np.array([0] * 80 + [1] * 20)
idx = stratified_subset(y, 50, seed=3)
len(idx), y[idx].sum()                 # (50, 10): 40 of class 0 and 10 of class 1
```
