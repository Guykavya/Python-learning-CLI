# Gini and entropy

Chapter section 6.2. A tree chooses splits that reduce **impurity**. For class counts `c_1 … c_K` with shares `p_k = c_k / Σ c`:

- `gini(counts) = 1 − Σ p_k²`: the chance that two random rows of the node have different labels;
- `entropy(counts) = − Σ p_k log₂ p_k` in bits, where a class with count 0 contributes 0 (the limit of `p log p` as `p → 0`).

Write both. Accept a list or array of counts. Raise `ValueError` if the counts are empty, all zero, or any count is negative.

## Example

```text
gini([50, 50]) -> 0.5      entropy([50, 50]) -> 1.0
gini([90, 10]) -> 0.18     entropy([100, 0]) -> 0.0      (no warning, no nan)
gini([])  -> ValueError
```
