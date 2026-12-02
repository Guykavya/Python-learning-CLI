# Expected calibration error

Chapter section 7.3. A model that says "90% sure" should be right about 90% of the time among such predictions. Group the predictions
by confidence into bins; in each bin compare the **mean confidence** with the **accuracy**. The expected calibration error is the
weighted average gap:

```
ECE = Σ over non-empty bins  (n_bin / n) · | mean confidence in bin − accuracy in bin |
```

Write `ece_table(conf, correct, bins=5)` (NumPy) for a two-class model, where `conf` is the probability of the predicted class
(between 0.5 and 1) and `correct` says whether that prediction was right:

- edges `np.linspace(0.5, 1.0, bins + 1)`; **the bin edge rule** (the chapter's): a bin contains `lo <= conf < hi`, except the last
  bin, which also contains `conf == 1.0`. So a confidence exactly on an inner edge belongs to the bin **above** it;
- return `(rows, ece)`: `rows` is a list with one tuple `(lo, hi, n, mean_conf, accuracy)` per **non-empty** bin, in increasing
  order (`n` an `int`, the others `float`s); `ece` a `float`;
- raise `ValueError` if a confidence is below 0.5 or above 1, or the lengths differ.

## Example

The tests check this case by hand:

```python
conf    = [0.55, 0.58, 0.62, 0.65, 0.68, 0.75, 0.85, 0.95, 0.99, 1.0]
correct = [1,    0,    1,    1,    0,    1,    1,    1,    1,    1]
rows, ece = ece_table(conf, correct, bins=5)
rows[0]        # (0.5, 0.6, 2, 0.565, 0.5)
ece            # 0.064  (= 0.2·0.065 + 0.3·0.01667 + 0.1·0.25 + 0.1·0.15 + 0.3·0.02)
```
