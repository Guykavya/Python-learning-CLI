- **One weight per class instead of per example.** `WeightedRandomSampler(1 / counts, ...)` then samples **class indices** 0 and 1
  as if they were example indices.
- **Integer division.** `1 / bincount(y)` in an integer tensor: `torch.bincount` returns `long`; convert to float first.
- **`replacement=False`.** It cannot draw more positives than exist and the shares drift back towards the data's 10%.
- **Weights from the whole dataset applied to the validation set.** Only the **training** loader is resampled; validation keeps the
  true class balance, or the metrics lie.
