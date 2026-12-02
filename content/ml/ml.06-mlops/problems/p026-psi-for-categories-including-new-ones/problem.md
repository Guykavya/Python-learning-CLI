# PSI for categories, including new ones

Chapter sections 7.2 and 9.2. For a categorical feature (the plan, the region) the bins are the categories. The reference is stored as
**shares** (`{"basic": 0.5, "standard": 0.35, "premium": 0.15}`), and the current window arrives as a list of values.
Write `psi_categorical(ref_shares, cur_values, eps=1e-4)`:

- `cats` = the **union** of the categories of `ref_shares` and of `cur_values`: a category that **appears** in production but was never
  in the reference must **count**, not be dropped; one that disappeared counts too;
- `p[c] = ref_shares.get(c, 0.0)`, `q[c] =` the share of `cur_values` equal to `c`;
- clip both from below at `eps` (so `ln(0)` never happens), then `sum((q - p) * ln(q / p))` as a plain `float`;
- an **empty** `cur_values` raises `ValueError` (there is no distribution to compare).

`cur_values` may be a list or a NumPy array of strings.

## Example

```python
ref = {"a": 0.5, "b": 0.5}
psi_categorical(ref, ["a"] * 6 + ["b"] * 2 + ["c"] * 2)    # 'c' is new: 0.018232 + 0.274887 + 1.519420 = 1.8125
psi_categorical(ref, ["a", "a", "b", "b"])                  # 0.0
```
