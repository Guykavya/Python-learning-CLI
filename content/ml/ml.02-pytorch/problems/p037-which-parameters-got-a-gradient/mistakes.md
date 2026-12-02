- **Thinking `l2` gets a gradient** because the detach comes "after" it. The detach is applied to `l2`'s output, so nothing flows into
  `l2`.
- **Thinking the skip branch is cut too.** The detach only affects `h`; `self.skip(x)` has its own path from the loss.
- **`l3.bias` as `True False`.** It is frozen with `requires_grad_(False)`, so it prints `False True`.
- **Counting 42.** The frozen `l3.bias` (3 elements) has no gradient and is not counted.
- **Last line `False`.** Modern PyTorch's `zero_grad()` sets gradients to `None`, not to zero tensors.
