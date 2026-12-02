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
