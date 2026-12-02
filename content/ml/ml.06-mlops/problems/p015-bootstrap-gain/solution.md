## Approach

The bootstrap imitates "draw a new holdout" by resampling rows with replacement. Using the same rows for both models cancels the part
of the noise that both share (a lucky batch of easy customers lifts both AUCs), so the interval measures only the **difference**; that
is why identical models give an interval of exactly `[0, 0]`. The percentile interval is read straight off the sorted gains. A
resample with a single class cannot define an AUC, so it is skipped (with a handful of positives this can happen often).

## Code

```python
def auc_gain(y, p_champ, p_cand, n_boot=80, seed=0):
    rng = np.random.default_rng(seed)
    y = np.asarray(y)
    gains = []
    for _ in range(n_boot):
        idx = rng.integers(0, len(y), len(y))
        if y[idx].min() == y[idx].max():
            continue
        gains.append(roc_auc_score(y[idx], p_cand[idx]) - roc_auc_score(y[idx], p_champ[idx]))
    lo, hi = np.percentile(gains, [2.5, 97.5])
    return float(np.mean(gains)), (float(lo), float(hi))


def should_promote(y, p_champion, p_candidate, n_boot=400, seed=0, min_gain=0.0):
    gain, (lo, hi) = auc_gain(y, p_champion, p_candidate, n_boot=n_boot, seed=seed)
    return {"gain": gain, "interval": (lo, hi), "promote": bool(lo > min_gain)}
```

## Complexity

`O(n_boot * n log n)`: each resample sorts `n` scores twice.

## Another way

A paired **permutation** or DeLong's test gives a p-value for the AUC difference without resampling. The bootstrap is easier to
explain and extends to any metric (F1, a cost at a threshold). More resamples (2,000 or more) make the interval ends stabler; 400 is
enough to see whether the lower bound is clearly above or below zero.
