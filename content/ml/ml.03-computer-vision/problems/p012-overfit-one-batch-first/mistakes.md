- **Returning the tensor** (`return loss`): the test expects a `float`; a tensor also keeps the whole graph alive.
- **Forgetting `zero_grad()`**: gradients accumulate over steps, the updates grow and the loss can bounce instead of falling.
- **A new batch every step**, or a fresh model inside the function: then it is no longer a one-batch memorisation test.
- **One step too many** (an extra forward pass after the loop "to report the final loss"): the test counts exactly `steps` forward
  passes.
- **`model.eval()`**: batch norm then uses running statistics that barely moved, and the healthy model may not reach 0.05.
