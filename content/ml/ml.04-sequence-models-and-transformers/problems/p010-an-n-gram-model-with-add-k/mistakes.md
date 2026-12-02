- **Counting `count(context)` over every occurrence**, including one at the very end of `train` that has no next token: the
  denominators are too large.
- **Averaging over `len(val)`** instead of the number of predicted positions `len(val) - (n - 1)`.
- **`log10` or `log2`** instead of the natural log: the chapter's losses (and `ln V` for a uniform guess) are in nats.
- **A special case for unseen contexts** (skip them, or give them probability 1): the rule is already in the formula, `1/V`.
- **Using `numpy` scalars as dictionary keys mixed with ints**: `np.int64(1)` and `1` hash equal, but converting once with `int()`
  avoids surprises with tensors.
