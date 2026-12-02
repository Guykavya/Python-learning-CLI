## Approach

Pairing removes the variation that both models share (easy and hard examples): only the examples where they disagree move the
difference. Resampling whole examples with the same indices for both models keeps that pairing in every bootstrap sample.

## Code

```python
import numpy as np

def paired(pa, pb, y, n_boot=2000, seed=0):
    """Paired comparison of two models' predictions on the same examples."""
    pa, pb, y = np.asarray(pa), np.asarray(pb), np.asarray(y)
    ca, cb = pa == y, pb == y
    b, c = int((ca & ~cb).sum()), int((~ca & cb).sum())
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(y), (n_boot, len(y)))
    diffs = ca[idx].mean(1) - cb[idx].mean(1)
    return {"diff": float(ca.mean() - cb.mean()), "only_A": b, "only_B": c,
            "ci": (float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5)))}
```

## Complexity

`O(n_boot · n)` time and memory for the index matrix (2,000 × 1,066 in the chapter: about 17 MB of `int64`). For very large `n`,
loop over bootstrap samples in chunks.

## Another way

The **exact McNemar test** (chapter 7.2) uses only `only_A` and `only_B`: under "equally good" each disagreement is a fair coin, so
`scipy.stats.binomtest(only_A, only_A + only_B, 0.5).pvalue` is the p-value. The interval says how large the difference may be, the
p-value only whether it is probably not zero.
