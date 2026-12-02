- **Relying on `torch.manual_seed` alone.** Dropout and initialisation draw from the same global state, so the shuffle order changes
  whenever the model changes.
- **Reseeding every epoch.** Then every epoch has the same order, which removes most of the benefit of shuffling.
- **`shuffle=True` without `generator`.** Correct shuffling, but not reproducible.
- **Forgetting `drop_last`.** A last batch of 1 or 2 examples gives a noisy step and breaks batch norm (a batch of 1 has no variance).
