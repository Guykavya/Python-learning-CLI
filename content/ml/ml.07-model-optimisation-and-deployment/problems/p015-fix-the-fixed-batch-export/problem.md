# Fix the fixed-batch export

Chapter section 5.5. A colleague exported the model and tested it with one example. It worked. In production, the first request that
arrives with three examples gets:

```text
[ONNXRuntimeError] : 2 : INVALID_ARGUMENT : Got invalid dimensions for input: x for the following indices
 index: 0 Got: 3 Expected: 1
 Please fix either the inputs/outputs or the model.
```

`solution.py` holds the colleague's `export_onnx(model, path, example)` and `onnx_predict(path)`. `onnx_predict` is fine. The bug is in
`export_onnx`: nothing tells the exporter that the **batch axis** may vary, so the example's batch size (1) was written into the file.

**Fix it.** Change only what is needed: keep the names `"x"` and `"logits"`, keep one self-contained file, keep the signature. The tests
export with **one** example and then run batches of 1, 3 and 64 and compare with PyTorch (`atol = 1e-5`), and also export with an
example of 5 and serve 2.

Use `torch`, `onnx` and `onnxruntime` only (no scikit-learn, pandas).

## Example

After the fix, `predict(np.zeros((64, 20), dtype=np.float32)).shape` is `(64, 4)` for a model exported with an example of shape `(1, 20)`.
