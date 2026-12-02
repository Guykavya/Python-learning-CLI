- **Removing the hook only on success.** When the forward pass raises (a wrong input shape), the hook stays and fires on every later
  call; the test checks that no hook is left after an error.
- **Keeping `output` with its graph.** Use `torch.no_grad()` (or `.detach()`), or the returned tensor keeps the whole forward graph
  alive.
- **Looking the name up among `named_children()` only.** Nested names like `"features.0"` come from `named_modules()`.
- **A bare `KeyError(layer_name)`.** It does not tell the user what the valid names are.
- **Calling `model.eval()` inside.** The statement asks to leave the mode alone; the caller decides.
