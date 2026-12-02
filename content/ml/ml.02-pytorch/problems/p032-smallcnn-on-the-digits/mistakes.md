- **Wrong `Linear` input size.** Forgetting that two pools leave `2 × 2` (writing `c2 * 8 * 8`) raises
  "mat1 and mat2 shapes cannot be multiplied".
- **No padding.** The sides become 6 → 3 → 1 and the head size changes; the network trains, but on less of the image.
- **`BatchNorm1d` instead of `BatchNorm2d`.** It expects `(N, C)` or `(N, C, L)` and fails on 4-D images.
- **ReLU or softmax after the last Linear.** The loss needs raw logits.
- **Evaluating in train mode.** Batch norm then uses the test batch's statistics and dropout stays on.
