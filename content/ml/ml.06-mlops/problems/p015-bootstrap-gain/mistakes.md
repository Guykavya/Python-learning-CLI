- **Two separate `rng.integers` calls** (one per model): the models see different rows, the difference is full of noise, and identical
  models no longer give `[0, 0]`.
- **Gain = champion minus candidate**: the sign flips and a better candidate looks worse.
- **`np.percentile(gains, [5, 95])`** or the standard deviation as the interval: the interval is the 2.5th to 97.5th percentile.
- **`lo >= min_gain`**: identical models (lower bound 0) would be promoted.
- **Not skipping one-class resamples**: with 2 positives in 40 labels `roc_auc_score` raises `ValueError`.
- **Building `rng` inside the loop**: every resample is then the same draw, and the interval collapses.
