## Hint 1

Which arguments of `torch.onnx.export` name the input and the output, and which one says that the first axis may change? Look at the
dictionary of `dynamic_axes`: its keys are the names you chose.

## Hint 2

For `onnx_predict`, the session is created once, and the function you return only calls `run`. What are the arguments of `run`
(`None` for "all outputs", and a dict from input name to array)?

## Hint 3

```text
export:  kwargs = {"dynamic_axes": {"x": {0: "batch"}, "logits": {0: "batch"}}} if dynamic_batch else {}
         with quiet(): torch.onnx.export(model, (torch.from_numpy(example),), str(path),
                       input_names=["x"], output_names=["logits"], external_data=False, **kwargs)
         return path
predict: sess = ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])
         return lambda xn: sess.run(None, {"x": xn})[0]
```
