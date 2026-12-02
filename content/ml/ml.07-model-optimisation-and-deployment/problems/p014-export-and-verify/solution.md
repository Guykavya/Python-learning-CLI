## Approach

The exporter **traces** the model with the example input and records every operation; the names you give become the interface of the
file. Without `dynamic_axes` the example's shape is frozen, including the batch size (problem 15 is about that). ONNX Runtime then loads the
file independently of PyTorch, and the parity test compares the two engines on the same inputs: float differences around `1e-6` are
normal (the operations are ordered differently), a big difference means a bug.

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


def export_onnx(model, path, example, dynamic_batch=True):
    """Write `model` as ONNX (input "x", output "logits"). With dynamic_batch the first axis may vary."""
    kwargs = {"dynamic_axes": {"x": {0: "batch"}, "logits": {0: "batch"}}} if dynamic_batch else {}
    with quiet():
        torch.onnx.export(model, (torch.from_numpy(example),), str(path),
                          input_names=["x"], output_names=["logits"], external_data=False, **kwargs)
    return path


def onnx_predict(path):
    """Load the file in ONNX Runtime. Returns a function: numpy array in, numpy logits out."""
    sess = ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])
    return lambda xn: sess.run(None, {"x": xn})[0]
```

## Complexity

Export is a one-off cost (seconds); a run is one pass of the graph per call. The file holds the weights once, so its size is about
`4 * parameters` bytes plus a few hundred bytes of graph.

## Another way

`external_data=True` keeps big weights in a side file (necessary above 2 GB); then you must copy both files together, and a size report
that looks only at the `.onnx` file reports a few KB (section 5.2). The test checks that only one file exists.
