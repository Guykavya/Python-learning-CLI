# The preprocessing contract

Chapter section 5.9. A model expects inputs with a certain scale. When a client forgets to normalise (or does it twice), nothing
crashes: the model just answers worse. One defence: put the **deterministic preprocessing inside the exported graph**, so the callers
send raw values and cannot forget.

Write `WithScaling(inner, mean, std)`, an `nn.Module` that wraps a model:

- `mean` and `std` (floats, lists or NumPy arrays; one value per feature or one value for all) are stored as **float32 buffers** named
  `mean` and `std` (`register_buffer`), not as parameters: they must not train, but they must be saved in the `state_dict` and in the
  exported file.
- `forward(x)` returns `inner((x - mean) / std)`.

The tests export `WithScaling` to ONNX and check that the file, fed with **raw** inputs (integers 0 to 16 as float32), equals the PyTorch
pipeline that normalises outside the model; that the graph contains a `Sub` and a `Div`; and that a **golden test** (a few raw inputs and
the answers the offline pipeline gave) catches a client that sends inverted values (`16 - x`).

Use `torch`, `onnx` and `onnxruntime` only (no scikit-learn, pandas).

## Example

```python
inner = nn.Linear(3, 2)
w = WithScaling(inner, [1.0, 2.0, 3.0], [1.0, 2.0, 4.0])
w(torch.tensor([[3.0, 6.0, 11.0]]))      # = inner(tensor([[2., 2., 2.]]))
```
