- **Leaving out the coupling terms** (`dx = dout · γ · inv_std`). It is the derivative if `μ` and `σ²` were constants, and they are
  not. Symptom: "dx disagrees with finite differences".
- **The biased variance in the running estimate.** Training still works, but evaluation is slightly different from PyTorch. Symptom:
  "running_var = 0.9 * 1 + 0.1 * UNBIASED variance".
- **Normalising with the unbiased variance**, or mixing the two up the other way round.
- **Using the batch statistics in evaluation mode.** A single example then gives `0/0`, and predictions depend on which other
  examples share the batch.
- **Updating the running statistics in evaluation mode.** The model drifts towards the test data.
- **Statistics over `axis=1`** (per example instead of per feature): that is layer normalisation, a different layer.
