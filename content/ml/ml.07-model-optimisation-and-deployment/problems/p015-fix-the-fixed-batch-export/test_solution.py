import numpy as np
import torch
from torch import nn

from solution import export_onnx, onnx_predict


def make_model():
    torch.manual_seed(5)
    return nn.Sequential(nn.Linear(20, 32), nn.ReLU(), nn.Linear(32, 4)).eval()


def test_batches_1_3_and_64_all_work(tmp_path):
    model = make_model()
    rng = np.random.default_rng(0)
    example = rng.random((1, 20)).astype(np.float32)
    export_onnx(model, tmp_path / "m.onnx", example)
    predict = onnx_predict(tmp_path / "m.onnx")
    for n in (1, 3, 64):
        x = rng.random((n, 20)).astype(np.float32)
        try:
            out = predict(x)
        except Exception as e:
            raise AssertionError(f"Batch {n} failed with: {str(e)[:120]!r}. The export froze the batch size of the example. Tell the exporter which axis may vary (dynamic_axes).") from None
        with torch.inference_mode():
            want = model(torch.from_numpy(x)).numpy()
        assert out.shape == (n, 4), f"Batch {n}: output shape {out.shape}, expected {(n, 4)}."
        assert np.abs(out - want).max() < 1e-5, f"Batch {n}: ONNX Runtime and PyTorch differ by more than 1e-5."


def test_the_names_are_unchanged(tmp_path):
    import onnxruntime as ort
    model = make_model()
    export_onnx(model, tmp_path / "m.onnx", np.zeros((1, 20), dtype=np.float32))
    sess = ort.InferenceSession(str(tmp_path / "m.onnx"), providers=["CPUExecutionProvider"])
    assert [i.name for i in sess.get_inputs()] == ["x"] and [o.name for o in sess.get_outputs()] == ["logits"], "Keep the names \"x\" and \"logits\": callers depend on them."


def test_exporting_with_a_bigger_example_is_also_fine(tmp_path):
    model = make_model()
    rng = np.random.default_rng(1)
    export_onnx(model, tmp_path / "m.onnx", rng.random((5, 20)).astype(np.float32))
    predict = onnx_predict(tmp_path / "m.onnx")
    assert predict(rng.random((2, 20)).astype(np.float32)).shape == (2, 4), "The dynamic axis must accept a batch size different from the example's (here 5 exported, 2 served)."


def test_one_file_only(tmp_path):
    export_onnx(make_model(), tmp_path / "m.onnx", np.zeros((1, 20), dtype=np.float32))
    assert [p.name for p in tmp_path.iterdir()] == ["m.onnx"], "Keep external_data=False: one self-contained file."
