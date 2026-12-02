- **Missing `/ N`**: the gradient is N times too large. Training still "works" with a smaller learning rate, which hides the bug,
  but every learning rate from a paper or the chapter is then wrong for you. The test names the factor.
- **Dividing by `C` instead of `N`**: the number of classes has nothing to do with the mean over examples.
- **`p[:, y] -= 1`**: subtracts 1 in whole columns, for every row at once.
- **Unstable softmax**: logits of 1000 give `nan` in the gradient, and one `nan` spreads to every weight in the next step.
- **Writing into `z`** (`z -= z.max(...)` then `z[...] -= 1`): the caller's logits change.
