## Approach

Name every array by its position, so the file says where each one belongs. Loading is a transaction: validate the whole file against
the network, and only then write. Copying into the existing arrays keeps every outside reference (an optimiser's parameter list,
its momentum buffers' pairing) valid.

## Code

```python
import numpy as np


def save_state(net, path):
    arrays = {}
    for i, layer in enumerate(net.layers):
        for j, arr in enumerate(layer.state()):
            arrays[f"layer{i}_{j}"] = arr
    np.savez(path, **arrays)


def load_state(net, path):
    with np.load(path) as data:
        saved = {key: data[key] for key in data.files}
    targets = []
    for i, layer in enumerate(net.layers):
        name = type(layer).__name__
        for j, arr in enumerate(layer.state()):
            key = f"layer{i}_{j}"
            if key not in saved:
                raise ValueError(f"layer {i} ({name}): array {j} is missing from the file")
            if saved[key].shape != arr.shape:
                raise ValueError(f"layer {i} ({name}): array {j} has shape {saved[key].shape} in the file, "
                                 f"the network expects {arr.shape}")
            targets.append((arr, saved.pop(key)))
    if saved:
        raise ValueError(f"the file has arrays the network does not: {sorted(saved)}")
    for arr, value in targets:
        arr[...] = value
```

## Cost

One pass over all arrays to save, two to load (check, copy). Memory: one copy of the saved arrays while loading.

## Another way

Name the keys by role instead of position (`"0.W"`, `"1.running_mean"`), as PyTorch's `state_dict` does. The names then survive
inserting a layer without state, and the error messages read better. The checking-first rule stays the same. Saving only the
parameters (`params()`) is the classic bug: a model with batch norm then predicts with running mean 0 and variance 1.
