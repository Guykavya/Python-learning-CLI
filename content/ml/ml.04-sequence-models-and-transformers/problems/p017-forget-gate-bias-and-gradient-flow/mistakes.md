- **Setting the first quarter** (`[0:H]`, the input gate): the ratio barely changes and the test comparing with the plain RNN fails.
- **Setting the bias without `torch.no_grad()`**: "a leaf Variable that requires grad is being used in an in-place operation".
- **Norm over the wrong axes** (`x.grad.norm(dim=2)` gives `(B, T)`): taking `[0]` then compares two batch items, not two time steps.
- **Loss on all outputs** (`out.sum()`): every step gets a direct gradient and the ratio is close to 1 for every model.
- **Drawing `x` before building the model**: different random numbers than the test's measurements; the orders of magnitude still hold,
  but the example values will not match.
