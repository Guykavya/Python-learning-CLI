- **Normalising each split with its own statistics** (or all data together): leakage, and the test images are shifted differently
  from what the model saw in training. The normalisation test compares test images with the training-statistics version.
- **A random split that is not stratified.** Close on average, but a class can end up under-represented in test; the test checks 25%
  of every class.
- **Seeding the model but not the loader** (no `generator=`): "same seed" runs then differ.
- **Restoring `best_state` made without `clone()`**: the "best" weights are the last weights (p022).
- **Forgetting `model.eval()`** in `evaluate` or `Predictor`: dropout and batch norm make results random and worse.
- **Importing sklearn for the split or metrics.** torch plus sklearn exceeds the 1 GiB memory cap and fails with a confusing error.
- **`weights_only=True` refusing the artefact** because it holds a `TorchVersion` or a dataclass: store `str(...)` and `asdict(cfg)`.
