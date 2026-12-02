- **Retraining first and checking the hash after**: you waste the training time and may report numbers computed on the wrong data.
- **Comparing file names** or modification times instead of the hash.
- **Recomputing the metrics with `run_experiment` but comparing them with the new ones**: compare with `rec["metrics"]`, the
  record of the original run.
- **A message with only one hash**: the learner then cannot tell whether the record or the file is the odd one out.
- **`RuntimeError`/`Exception`** instead of `ValueError`: the statement fixes the type so callers can catch it.
- **Tolerance too loose** (`np.isclose` with default `rtol`): a real drift of 1e-6 passes as "reproduced".
