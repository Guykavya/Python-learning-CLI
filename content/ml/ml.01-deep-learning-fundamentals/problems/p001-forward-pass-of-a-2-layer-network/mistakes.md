- **Activation on the last layer.** Symptom: "the LAST layer has no activation". With ReLU at the output, negative scores become 0
  and the network can never say "no".
- **No activation on the hidden layer.** Symptom: row 1 of the example gives -3.0 instead of -2.5. Without it the network is one big
  linear map (section 1.2).
- **`W @ A` instead of `A @ W`.** With batch-first shapes the examples are rows; `W @ A` fails on shapes or, for square matrices,
  silently mixes examples together (the "batch equals rows stacked" test).
- **Hard-coding two layers** (`W1, b1 = params[0]; W2, b2 = params[1]`): the 1-layer and 3-layer networks then fail.
- **Writing into `X`** with `X += ...` or `X[:] = ...`: the caller's data changes.
