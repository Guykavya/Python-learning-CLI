# Fix: training on sorted data

Chapter sections 1.3, 5.3 and common trap 3. Your `solution.py` holds a fine-tuning loop that looks complete: AdamW, warm-up and
decay, clipping, dynamic padding. A colleague trains it on a file that is **sorted by label** (all negative reviews first) and gets
strange results: the loss of each epoch swings, and the model's answers depend on which class it saw last.

The bug: the loop walks through the examples in the order they come. With sorted data every batch holds **one class only**: for a
few dozen steps the model learns "always negative", then "always positive".

Fix `fit_classifier` so that every epoch uses a **new seeded shuffle** of the examples. Change only what is needed; keep the names,
the signature and everything else. The tests:

- the first three batches of the first epoch each contain **both** labels (the test records every training batch);
- the first batch of epoch 2 is not the first batch of epoch 1 (a new order each epoch);
- every example is used exactly once per epoch;
- held-out accuracy ≥ 0.9 on new reviews (the fixed reference reaches 1.0 on seeds 0, 1 and 2);
- the same seed gives the same model.

Use only torch, NumPy and transformers (no scikit-learn, SciPy, pandas or `datasets`: with torch loaded they do not fit in the
runner's memory limit).

## Example

```python
x = np.array([0] * 100 + [1] * 100)                 # sorted labels
order = np.arange(200)
x[order[:32]].tolist().count(1)                      # 0: the first batch is all negative
```
