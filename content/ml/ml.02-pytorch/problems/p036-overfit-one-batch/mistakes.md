- **Training the caller's model.** It comes back memorised on one batch, and the real training starts from a broken state.
- **Optimiser on the original's parameters** while computing the loss with the copy: the copy never changes, so the answer is
  always `False`.
- **Shuffling or new data each step.** The point is one fixed batch; with new batches the loss cannot go to 0.
- **Returning `True` when the loss merely falls.** A detached model's loss falls too (its last layer learns); the threshold matters.
- **Too few steps or a tiny learning rate.** Then a healthy model also "fails"; 200 Adam steps at 1e-2 suits small models.
