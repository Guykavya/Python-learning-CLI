- **Not removing hooks.** They keep running on every later forward pass and keep the `stats` dict alive.
- **Removing them only on success.** If the forward pass raises, hooks stay registered; use `finally`.
- **A lambda in a loop.** `lambda m, i, o: stats.update({name: ...})` captures the variable `name`, not its value: every layer writes
  under the last name.
- **Using `inputs` instead of `output`.** `inputs` is a **tuple** of the layer's inputs; the statistics are about what it outputs.
- **Hooking by type name strings** (`"ReLU" in str(m)`): fragile; use `isinstance`.
