- **Only `torch.manual_seed`.** NumPy augmentation or Python shuffles stay random, so runs differ.
- **`np.random.default_rng(seed)` inside `seed_everything`.** That creates a *new* generator and throws it away; it does not seed the
  global one that `np.random.rand` uses.
- **Seeding once at the top and expecting two runs in the same process to match.** The second run starts from wherever the first left
  the generators; seed again before each run.
- **Picking the best seed and reporting it.** That is overfitting to the seed.
