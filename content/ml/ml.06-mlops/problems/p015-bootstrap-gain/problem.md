# Bootstrap gain

Chapter sections 4.2 and 9.2. "The candidate's AUC is 0.004 higher" is a number from **one** sample. A **paired bootstrap** shows how
much that number would move if the holdout were drawn again. Write two functions (`numpy` and `roc_auc_score` are imported for you):

**`auc_gain(y, p_champ, p_cand, n_boot=200, seed=0)`**
- `rng = np.random.default_rng(seed)`; repeat `n_boot` times: draw **one** index array `idx = rng.integers(0, len(y), len(y))`, and
  compute `roc_auc_score(y[idx], p_cand[idx]) - roc_auc_score(y[idx], p_champ[idx])`. The **same** `idx` is used for both models
  (that is what "paired" means);
- skip a resample in which `y[idx]` has only one class (AUC is undefined there);
- return `(mean, (lo, hi))`: the mean of the kept gains and their 2.5th and 97.5th percentiles, all plain `float`s.

**`should_promote(y, p_champion, p_candidate, n_boot=400, seed=0, min_gain=0.0)`**
- return a dict `{"gain": mean, "interval": (lo, hi), "promote": bool}` using `auc_gain`;
- `promote` is `True` only when the **lower bound** is strictly greater than `min_gain`.

`y` is a NumPy array of 0/1 labels; the probabilities are NumPy arrays of the same length.

## Example

```python
y = (rng.random(1500) < 0.3).astype(int)
should_promote(y, strong, strong)["interval"]      # (0.0, 0.0): identical models can never differ
should_promote(y, weak, strong)["promote"]         # True: the lower bound is far above 0
should_promote(y, strong, weak)["promote"]         # False
```
