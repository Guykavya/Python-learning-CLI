- **`y = x`** (no shift): the model learns to copy its input; the loss falls to almost 0 and means nothing.
- **Shifting the wrong way** (`y = data[i - 1 : i + T - 1]`): the target is the previous token.
- **The upper bound `len(data) - T`**: the last start reads `data[len(data)]` for the final target, which is out of range (or a
  shorter slice that cannot be stacked).
- **Using `torch.randint` without `generator=gen`**: two calls with the same seeded generator give different batches.
