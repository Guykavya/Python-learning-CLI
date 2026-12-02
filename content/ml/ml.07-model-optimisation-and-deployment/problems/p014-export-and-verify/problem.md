# Export and verify

Chapter sections 5.2 to 5.4. ONNX is a file format for models that ONNX Runtime can run without PyTorch. Never trust an export until you
have compared its answers with the original: **a parity check after every export**.

`solution.py` imports what you need. Write two functions:

1. `export_onnx(model, path, example, dynamic_batch=True)`: call `torch.onnx.export(model, (torch.from_numpy(example),), str(path), ...)`
   with `input_names=["x"]`, `output_names=["logits"]` and `external_data=False` (one self-contained file, not a `.onnx` plus a side
   file of weights). When `dynamic_batch` is true also pass
   `dynamic_axes={"x": {0: "batch"}, "logits": {0: "batch"}}`, so any batch size is accepted. Wrap the call in `with quiet():`
   (the exporter prints a lot). Return `path`.
2. `onnx_predict(path)`: create an `ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])` and return a function that takes a
   NumPy `float32` array and returns the logits (`sess.run(None, {"x": xn})[0]`).

The tests export a small MLP with **one** example, then check that the outputs equal PyTorch's (`atol = 1e-5`) for a batch of 1 and a
batch of 7, that exactly one file was written, and that the input and output names are as above. Keep the test light: a tiny model.

## Example

```python
export_onnx(model, "m.onnx", x[:1])
predict = onnx_predict("m.onnx")
np.abs(predict(x) - torch_logits).max()      # about 1e-7
```
