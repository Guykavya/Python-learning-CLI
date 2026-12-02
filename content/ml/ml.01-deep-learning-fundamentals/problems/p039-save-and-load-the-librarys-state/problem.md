# Save and load the library's state

Chapter sections 13.1 and 13.2. A trained model is only useful if you can save it and load it back **exactly**. The chapter's
`nnlib.save` and `nnlib.load` work, but a file from a different architecture fails with a confusing message, or half-loads. Write
stricter versions.

The network you receive is a `Sequential` with a list `net.layers`. Every layer has `state()`, which returns the list of arrays that
define it: `[W, b]` for `Linear`, `[gamma, beta, running_mean, running_var]` for `BatchNorm1d`, `[]` for `Tanh`.

Write two functions (NumPy only):

1. `save_state(net, path)`: one `np.savez(path, **arrays)` call, where the key of array `j` of layer `i` (positions in
   `net.layers` and in `state()`) is `f"layer{i}_{j}"`.
2. `load_state(net, path)`:
   - read the file (`with np.load(path) as data:` closes it again);
   - **first check everything**: every key the network needs is in the file, every shape matches, and the file has no keys the network
     does not need. Any problem raises `ValueError`; a key or shape problem names the layer, like
     `"layer 3 (Linear): array 0 has shape (8, 3) in the file, the network expects (8, 5)"` (`type(layer).__name__` gives the class name);
   - **then** copy each array **into** the existing one (`arr[...] = saved`). Never replace the array objects: an optimiser holds
     references to them.

## Example

```text
a = build(seed=0)            # Linear(6, 8), BatchNorm1d(8), Tanh(), Linear(8, 3)
save_state(a, tmp_path / "model.npz")
#   keys: layer0_0, layer0_1, layer1_0 ... layer1_3, layer3_0, layer3_1   (Tanh has no state)
b = build(seed=7)
load_state(b, tmp_path / "model.npz")
np.array_equal(a.forward(X, train=False), b.forward(X, train=False))   -> True
```
