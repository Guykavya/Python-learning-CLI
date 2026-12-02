- **Removing the augmentation altogether.** Validation is now clean, but the training data lost its augmentation; the test reads a
  training item thirty times and expects more than one version.
- **Fixing only `no_grad`.** `torch.no_grad()` does not switch dropout or batch norm off; only `model.eval()` does.
- **Calling `model.train()` at the end of `evaluate` without `eval()` first**: the score is still random.
- **Re-seeding the generator in `__getitem__`** to make validation repeatable. Every training read then gets the same shift, which is no
  augmentation at all.
