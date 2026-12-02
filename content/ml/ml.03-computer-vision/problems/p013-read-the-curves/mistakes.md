- **Checking `nan` with `== float("nan")`.** `nan` is never equal to anything, itself included. Use `math.isfinite` (or `math.isnan`).
- **Rules in another order.** A `nan` run then comes back as "good" (every comparison with `nan` is `False`), or an underfit run with a
  rising validation loss as "overfit".
- **`>=` instead of `>`.** A training loss that exactly halved is not "underfit" by the rule.
- **Only checking the training list for `inf`.** A validation loss of `inf` is a divergence too.
- **No `ValueError`** for curves of different lengths or a single epoch.
