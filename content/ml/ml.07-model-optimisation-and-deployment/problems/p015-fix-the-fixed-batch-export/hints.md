## Hint 1

Read the error: "Expected: 1". Where did the number 1 come from when the file was written? What does the exporter know about the input
besides its example?

## Hint 2

`torch.onnx.export` has an argument that lists, for each named input and output, which axes are **dynamic**. Which names must appear in
it, and which axis number is the batch?

## Hint 3

```text
torch.onnx.export(model, (example_tensor,), path,
                  input_names=["x"], output_names=["logits"], external_data=False,
                  dynamic_axes={"x": {0: "batch"}, "logits": {0: "batch"}})
```
