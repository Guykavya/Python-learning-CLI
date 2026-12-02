- **Calling `.eval()` on the batch norms once, before the training loop.** The loop calls `model.train()` each epoch, which switches
  them back; the running statistics then drift. Call `train_mode` instead of `model.train()`.
- **`model.eval()` for the whole model** when `bn_fixed`: dropout in the head is switched off too.
- **Re-creating the whole head** (`nn.Sequential(...)` with new pooling and dropout layers) is fine in spirit, but the test checks that
  only the last `Linear` is new and the other head layers keep their settings.
- **Freezing the head as well** (`for p in model.parameters()`): nothing trains.
- **Building the optimiser before replacing the head**: it holds the old head's parameters and never updates the new one.
