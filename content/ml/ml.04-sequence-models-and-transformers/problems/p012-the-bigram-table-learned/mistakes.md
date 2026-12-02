- **Targets not shifted** (`y = data[:-1]`): the model learns to predict the current token and the loss goes far *below* the bigram
  bound; the test says your loss is suspiciously low.
- **Softmax before `F.cross_entropy`**: the loss is computed on probabilities treated as logits and stalls well above the bound.
- **Missing `zero_grad()`**: gradients accumulate and Adam's normalised steps hide it partly, but the result is not reproducible.
- **Creating the model before `torch.manual_seed(seed)`**: two calls with the same seed give different tables.
