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
    for arr, value in targets:                     # only now change anything: a failed load leaves the network as it was
        arr[...] = value
