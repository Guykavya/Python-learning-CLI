- **Fixing only `zero_grad`.** The model learns, but the history holds tensors and memory grows with every batch.
- **Calling `zero_grad()` after `backward()` and before `step()`.** The step then uses zero gradients and nothing learns.
- **`model.zero_grad()` vs `optimizer.zero_grad()`.** Both clear the same `.grad` here; the optimiser's version clears only the
  parameters it manages, which matters when part of a model is frozen.
- **`total += loss.detach()`.** Graph freed, but the history entries are still tensors, not floats.
- **Changing the optimiser or learning rate** to "fix" learning: the test passes its own optimiser; the bug is in the loop.
