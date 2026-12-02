- **Saving `model.state_dict()` without `clone()`.** The "best" dict is a view of the live weights, so restoring it restores the last
  weights. The restore test catches this.
- **Not restoring at all.** Early stopping then only saves time; the model returned is `patience` epochs past its best.
- **Never resetting the counter.** Then training stops after `patience` bad epochs in total, not in a row.
- **Comparing with `<=`.** A flat validation loss would count as an improvement forever and never stop.
- **Evaluating in train mode.** With dropout, the validation loss is noisy, and early stopping reacts to noise.
