- **`<=` instead of `<`.** A tie then moves the best to the later epoch, and you restore later (often more overfitted) weights.
  Symptom: "an equal loss is NOT an improvement".
- **Counting epochs from 0.** Every answer is one too small.
- **Checking the age only when there was no improvement.** It works for `patience ≥ 1` but not for `patience = 0`.
- **Returning the stop epoch as the epoch to restore.** The point of early stopping is to go back to `best_epoch`, not to keep the
  weights of the last epoch.
- **`best − loss > min_delta`**: the same idea, but with floating-point subtraction the edge cases can land on the other side;
  compare `loss < best − min_delta` as the statement says.
