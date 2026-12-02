## Approach

The exporter traces with a concrete tensor, so every dimension is a number unless you say otherwise. `dynamic_axes` maps each input or
output name to the axes that may change (`{0: "batch"}` = axis 0, called "batch"). Both the input **and** the output need it, otherwise
the output still claims a fixed size.

## Code

```python
import contextlib
import os

import numpy as np
import onnxruntime as ort
import torch


@contextlib.contextmanager
def quiet():
    """Hide the progress chatter that the exporter prints."""
    with open(os.devnull, "w", encoding="utf-8") as dn, contextlib.redirect_stdout(dn), contextlib.redirect_stderr(dn):
        yield


def export_onnx(model, path, example):
    """Write `model` as ONNX (input "x", output "logits"). Any batch size must work."""
    with quiet():
        torch.onnx.export(model, (torch.from_numpy(example),), str(path),
                          input_names=["x"], output_names=["logits"], external_data=False,
                          dynamic_axes={"x": {0: "batch"}, "logits": {0: "batch"}})
    return path


def onnx_predict(path):
    """Load the file in ONNX Runtime. Returns a function: numpy array in, numpy logits out."""
    sess = ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])
    return lambda xn: sess.run(None, {"x": xn})[0]
```

## Complexity

No change in cost: a dynamic axis only turns a constant in the graph into a symbol resolved at run time.

## Another way

Write a test that exports with one example and serves a different batch size (what the tests do), and keep it in CI: **test the exported model with a batch size different from the one you exported with**. You could also export with `dynamic_shapes` on the newer exporter; the idea is identical.
