- **`t.to(device)` without using the result.** For tensors `.to` is not in place; the original stays on the CPU.
- **Turning tuples into lists.** Code downstream that unpacks or hashes the tuple may break; rebuild with `tuple(...)`.
- **Assigning into the input** (`obj[k] = obj[k].to(d)`): the caller's batch changes under its feet.
- **Deciding the device at import** (`DEVICE = "cuda" if ... else "cpu"` at module level): fine in a script, but tests and notebooks
  cannot change it afterwards.
- **Hard-coding `"cuda"`.** The same script then crashes on a laptop.
