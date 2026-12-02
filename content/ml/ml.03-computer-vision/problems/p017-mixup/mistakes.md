- **A new `λ` per image** (`rng.beta(alpha, alpha, size=N)`): a valid variant, but not what is asked; the test compares `x_mix` with
  `lam * x + (1 - lam) * x[perm]` for the returned scalar `lam`.
- **Mixing labels as integers** (`lam * y + (1 - lam) * y[perm]`): a class "2.4" means nothing. Mix one-hot rows.
- **`torch.log(F.softmax(z))`**: works for small logits, gives `-inf` and `nan` for large ones. Use `F.log_softmax`.
- **`.sum()` over the whole batch instead of `.mean()` over rows**: the loss scales with the batch size.
- **Returning `lam` as a NumPy float or tensor**: the statement asks for a Python `float`.
