- **Shuffling once outside the epoch loop** with `np.random.shuffle`: batches are mixed, but epoch 2 repeats epoch 1's order, and
  without a seed the run is not reproducible.
- **A new `default_rng(seed)` inside the epoch loop**: every epoch gets the same permutation.
- **Shuffling `ids` but not `labels`** (or the reverse): the labels no longer belong to the texts; accuracy falls to chance.
- **Using `random.shuffle` on `ids` in place**: changes the caller's list.
