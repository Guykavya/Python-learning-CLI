- **Calling `model.grads()` once, before the loop.** If `backward` assigns new arrays (`self.dW = ...`), the list you took first
  still holds the old ones. Pass `model.grads()` to `step` after every `backward`.
- **Forgetting `/ N` in the loss gradient.** The gradient checks fail with a factor of the batch size.
- **Batch-norm backward without the coupling terms.** Symptom: the batch-norm gradient check fails on the weights before it.
- **`predict` in training mode.** Dropout stays on and batch norm uses the batch statistics. Symptom: "val_acc must be measured in
  evaluation mode", or a low, noisy accuracy.
- **Decaying biases and batch-norm parameters.** Weight decay is for weight matrices (`ndim ≥ 2`).
- **Making the shuffle generator inside the epoch loop**, so every epoch has the same order.
- **A Tanh backward that uses the input instead of the output** works (`1 − tanh(x)²`) but recomputes `tanh`; storing the output is
  cheaper. Mixing them up (`1 − x²`) fails the gradient check.
