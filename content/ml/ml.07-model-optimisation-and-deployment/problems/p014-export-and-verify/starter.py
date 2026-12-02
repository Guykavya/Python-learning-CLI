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
    raise NotImplementedError


def onnx_predict(path):
    """Load the file in ONNX Runtime. Returns a function: numpy array in, numpy logits out."""
    raise NotImplementedError
