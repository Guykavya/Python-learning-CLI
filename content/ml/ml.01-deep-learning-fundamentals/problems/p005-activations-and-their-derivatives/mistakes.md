- **The naive sigmoid** `1 / (1 + np.exp(-z))`: correct values, but `exp(1000)` overflows and NumPy warns (the test turns the
  warning into `FloatingPointError`). In a training run the warning floods the screen.
- **`np.empty_like(z)` on an int input**: the output is an int array, so 0.73 is stored as 0. Convert to float first.
- **`d_relu` at 0 equal to 1** (`z >= 0`): the convention here and in PyTorch is 0. It rarely matters in training but the test fixes it.
- **`d_leaky_relu` returning 0 for negative z**: that is plain ReLU's derivative; the whole point of the leak is the slope `alpha`.
- **`d_sigmoid` written as `sigmoid(z) * (1 - z)`**: the factor uses the output `s`, not the input `z`. The finite-difference test catches it.
