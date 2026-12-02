- **A plain tensor attribute.** `self.mean = torch.zeros(dim)` works in a forward pass but is missing from `state_dict` (a saved
  model forgets its statistics) and is not converted by `.double()` or moved by `.to(device)`.
- **`nn.Parameter` for the mean.** The optimiser would then "train" it with gradients, and weight decay would shrink it.
- **Updating in eval mode.** Evaluation would then change the model; two evaluations of the same data would disagree.
- **Updating with the graph attached.** Without `no_grad`/`detach` the buffer remembers every batch's graph and memory grows.
- **The momentum backwards.** PyTorch's convention: `new = (1 - momentum) * old + momentum * batch`, so `momentum=0.1` moves slowly.
