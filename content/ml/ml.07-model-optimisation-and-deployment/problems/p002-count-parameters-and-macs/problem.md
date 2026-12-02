# Count parameters and MACs

Chapter sections 1.2 and 4.4. Write two functions that predict the size and the work of a model **without running it**.

- `count_params(model)`: the number of parameters (weights **and** biases).
- `count_macs(model, input_shape)`: the multiply-accumulates for **one example**. `input_shape` has no batch dimension: `(n,)` for a
  vector or `(channels, height, width)` for an image.

`model` is an `nn.Sequential` made of `Linear`, `Conv2d`, `MaxPool2d`, `Flatten` and `ReLU` layers. Only `Linear` and `Conv2d` have MACs:

- `Linear(a, b)`: `a * b`.
- `Conv2d`: `out_h * out_w * out_channels * in_channels * kh * kw` (use the layer's `kernel_size`, `stride` and `padding`; assume
  `groups = 1`, `dilation = 1`). The output size is `(size + 2 * padding - kernel) // stride + 1`.
- `MaxPool2d(k)` halves nothing by magic: the size becomes `size // k`. It and the other layers cost no MACs but change the shape you
  track. Biases are never MACs.

`torch` is available; do not import scikit-learn, pandas or MLflow (the runner has little memory).

## Example

```python
m = nn.Sequential(nn.Linear(64, 1024), nn.ReLU(), nn.Linear(1024, 10))
count_params(m)           # 76810
count_macs(m, (64,))      # 75776
```
