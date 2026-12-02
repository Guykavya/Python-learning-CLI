- **A `Flatten` + `Linear(w2 * 4 * 4, ...)` head.** It fits 8x8 images only; the 16x16 test fails with a shape error. Global average
  pooling first.
- **Convolutions with bias, or a wider stem**: the budget test reports the count; check the biggest block first.
- **ResBlock written without the projection**: the down-sampling block cannot add `x` (16 channels, 8x8) to `F(x)` (32 channels, 4x4).
- **Softmax or ReLU after the last `Linear`.** The test's loss expects logits; accuracy then stays low.
- **Defining layers inside `forward`.** They get new random weights every call and are never trained.
