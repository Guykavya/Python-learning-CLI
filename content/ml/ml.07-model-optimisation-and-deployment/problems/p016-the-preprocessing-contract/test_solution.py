import contextlib
import os

import numpy as np
import onnx
import onnxruntime as ort
import torch
from torch import nn

from solution import WithScaling


def export(model, path, example):
    with open(os.devnull, "w") as dn, contextlib.redirect_stdout(dn), contextlib.redirect_stderr(dn):
        torch.onnx.export(model, (torch.from_numpy(example),), str(path), input_names=["x"], output_names=["logits"],
                          external_data=False, dynamic_axes={"x": {0: "batch"}, "logits": {0: "batch"}})


def make(mean=8.0, std=4.0):
    torch.manual_seed(4)
    inner = nn.Sequential(nn.Linear(10, 12), nn.ReLU(), nn.Linear(12, 3)).eval()
    return inner, WithScaling(inner, np.full(10, mean), np.full(10, std)).eval()


def raw_inputs(n=30, seed=0):
    return np.random.default_rng(seed).integers(0, 17, size=(n, 10)).astype(np.float32)      # raw sensor values 0..16


def test_forward_normalises_inside_the_model():
    inner, wrapped = make()
    x = torch.from_numpy(raw_inputs())
    with torch.inference_mode():
        assert torch.allclose(wrapped(x), inner((x - 8.0) / 4.0), atol=1e-6), "forward must compute inner((x - mean) / std)."


def test_mean_and_std_are_buffers_that_travel_with_the_model():
    _, wrapped = make()
    names = sorted(name for name, _ in wrapped.named_buffers())
    assert names == ["mean", "std"], f"Buffers found: {names}. Use register_buffer('mean', ...) and register_buffer('std', ...) so they are saved in state_dict and exported."
    assert not any(p.requires_grad and "mean" in n for n, p in wrapped.named_parameters()), "mean and std are constants, not trainable parameters."
    assert wrapped.mean.dtype == torch.float32, "Store them as float32 (torch.as_tensor(..., dtype=torch.float32))."


def test_the_exported_model_on_raw_inputs_equals_the_pytorch_pipeline(tmp_path):
    inner, wrapped = make()
    x = raw_inputs()
    export(wrapped, tmp_path / "w.onnx", x[:1])
    sess = ort.InferenceSession(str(tmp_path / "w.onnx"), providers=["CPUExecutionProvider"])
    got = sess.run(None, {"x": x})[0]
    with torch.inference_mode():
        want = inner(torch.from_numpy((x - 8.0) / 4.0)).numpy()               # the pipeline that normalises OUTSIDE
    assert np.abs(got - want).max() < 1e-5, "The ONNX model fed with RAW values must equal the pipeline that normalises outside. Is the normalisation inside forward?"


def test_the_graph_contains_the_scaling_operations(tmp_path):
    _, wrapped = make()
    export(wrapped, tmp_path / "w.onnx", raw_inputs(1))
    ops = [n.op_type for n in onnx.load(str(tmp_path / "w.onnx")).graph.node]
    assert "Sub" in ops and "Div" in ops, f"The graph has {ops}: expected a Sub (minus mean) and a Div (by std) before the first layer."


def test_a_golden_test_catches_an_inverted_client(tmp_path):
    inner, wrapped = make()
    x = raw_inputs(40, seed=3)
    export(wrapped, tmp_path / "w.onnx", x[:1])
    sess = ort.InferenceSession(str(tmp_path / "w.onnx"), providers=["CPUExecutionProvider"])
    with torch.inference_mode():
        golden = inner(torch.from_numpy((x - 8.0) / 4.0)).numpy()
    assert np.allclose(sess.run(None, {"x": x})[0], golden, atol=1e-4), "A correct client matches the golden answers."
    assert not np.allclose(sess.run(None, {"x": 16.0 - x})[0], golden, atol=1e-4), "An inverted client (16 - x) must NOT match: that is what the golden test is for."


def test_per_feature_statistics_broadcast():
    inner = nn.Linear(3, 2).eval()
    w = WithScaling(inner, [1.0, 2.0, 3.0], [1.0, 2.0, 4.0]).eval()
    x = torch.tensor([[3.0, 6.0, 11.0]])
    with torch.inference_mode():
        assert torch.allclose(w(x), inner(torch.tensor([[2.0, 2.0, 2.0]])), atol=1e-6), "Each feature uses its own mean and std: (3-1)/1, (6-2)/2, (11-3)/4 = 2, 2, 2."
