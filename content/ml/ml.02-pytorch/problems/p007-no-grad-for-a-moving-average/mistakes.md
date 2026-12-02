- **Forgetting `no_grad`.** `t.mul_(tau)` on a leaf that requires grad raises "a leaf Variable that requires grad is being used in an
  in-place operation".
- **Rebinding instead of updating.** `t = tau * t + (1 - tau) * o` only changes the loop variable; the module keeps its old tensor.
- **`target.weight = nn.Parameter(...)`.** It replaces the parameter object, so an optimiser holding the old one no longer updates it.
- **Swapping `tau` and `1 - tau`.** Then the target jumps almost all the way to the online model at every step.
- **Calling `online.zero_grad()`** or a backward pass inside the update: the online model's training step loses its gradients.
