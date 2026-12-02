## Hint 1

Which arrays does a batch-norm layer need at evaluation time that are not "parameters"? If you save only `W` and `b`, what will a
loaded model use as its running mean?

## Hint 2

Why check first and copy afterwards? Imagine a file that matches layers 0 and 1 but not layer 3: if you copy as you check, the network
is left half old and half new. Collect `(target array, saved array)` pairs while checking; copy them all at the end.

## Hint 3

```text
save: arrays = {f"layer{i}_{j}": arr for each layer i, each arr j in layer.state()}; np.savez(path, **arrays)
load: with np.load(path) as data: saved = {k: data[k] for k in data.files}
      pairs = []
      for i, layer: for j, arr in layer.state():
          key missing -> ValueError("layer i (Class): ...");  shape differs -> ValueError("layer i (Class): ...")
          pairs.append((arr, saved.pop(key)))
      if saved still has keys -> ValueError
      for arr, value in pairs: arr[...] = value
```
