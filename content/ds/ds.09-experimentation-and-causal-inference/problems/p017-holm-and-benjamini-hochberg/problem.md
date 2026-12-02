# Holm and Benjamini-Hochberg

Chapter sections 7.2 and 7.3. Test many things (20 metrics, segments, variants) and the chance of at least one false positive grows fast (`1 − 0.95²⁰ = 64%` for 20 independent tests). Two standard corrections:

- **Holm** (controls the family-wise error rate, the chance of *any* false claim): sort the p-values `p_(1) ≤ … ≤ p_(m)`; reject `p_(k)` while `p_(k) ≤ α / (m − k + 1)` and **stop at the first failure**.
- **Benjamini-Hochberg** (controls the false discovery rate, the expected share of false claims): sort the p-values, find the **largest** `k` with `p_(k) ≤ (k / m) · q`, and reject the `k` smallest.

Write `holm(p, alpha=0.05)` and `benjamini_hochberg(p, q=0.05)`. Both take a sequence of p-values **in any order** and return a boolean NumPy array of reject flags **in the original order**.

The tests compare with `statsmodels.stats.multitest.multipletests` (`method="holm"` and `"fdr_bh"`).

## Example

```text
p = [0.04, 0.001, 0.03, 0.2],  alpha = 0.05
Holm: sorted 0.001 <= 0.05/4 yes; 0.03 <= 0.05/3 = 0.0167 no -> stop: reject only the 2nd  -> [False, True, False, False]
```
