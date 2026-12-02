import numpy as np
import torch
from torch import nn

from solution import export_onnx, onnx_predict


def make_model():
    torch.manual_seed(2)
    return nn.Sequential(nn.Linear(16, 24), nn.ReLU(), nn.Linear(24, 5)).eval()


def torch_logits(model, x):
    with torch.inference_mode():
        return model(torch.from_numpy(x)).numpy()


def test_one_self_contained_file_is_written(tmp_path):
    model = make_model()
    x = np.random.default_rng(0).random((4, 16)).astype(np.float32)
    path = export_onnx(model, tmp_path / "m.onnx", x[:1])
    files = sorted(p.name for p in tmp_path.iterdir())
    assert files == ["m.onnx"], f"The folder holds {files}: ship ONE file. Pass external_data=False so the weights are not left in a side file."
    assert (tmp_path / "m.onnx").stat().st_size > 16 * 24 * 4, "The file must contain the weights (at least 1.5 KB here)."
    assert str(path) == str(tmp_path / "m.onnx"), "Return the path you wrote to."


def test_batch_of_one_matches_pytorch(tmp_path):
    model = make_model()
    x = np.random.default_rng(1).random((7, 16)).astype(np.float32)
    export_onnx(model, tmp_path / "m.onnx", x[:1])
    predict = onnx_predict(tmp_path / "m.onnx")
    assert np.allclose(predict(x[:1]), torch_logits(model, x[:1]), atol=1e-5), "ONNX Runtime and PyTorch must agree to 1e-5 on one example."


def test_a_batch_of_seven_matches_pytorch(tmp_path):
    model = make_model()
    x = np.random.default_rng(2).random((7, 16)).astype(np.float32)
    export_onnx(model, tmp_path / "m.onnx", x[:1])       # exported with ONE example, run with seven
    predict = onnx_predict(tmp_path / "m.onnx")
    out = predict(x)
    assert out.shape == (7, 5), f"The output shape is {out.shape}; expected (7, 5). The batch axis must be dynamic (dynamic_axes for \"x\" and \"logits\")."
    assert np.abs(out - torch_logits(model, x)).max() < 1e-5, "Logits differ from PyTorch by more than 1e-5."
    assert (out.argmax(1) == torch_logits(model, x).argmax(1)).all(), "The predicted classes must be identical."


def test_names_and_dtype(tmp_path):
    model = make_model()
    x = np.zeros((1, 16), dtype=np.float32)
    export_onnx(model, tmp_path / "m.onnx", x)
    import onnxruntime as ort
    sess = ort.InferenceSession(str(tmp_path / "m.onnx"), providers=["CPUExecutionProvider"])
    assert [i.name for i in sess.get_inputs()] == ["x"], "Name the input \"x\" (input_names=[\"x\"])."
    assert [o.name for o in sess.get_outputs()] == ["logits"], "Name the output \"logits\" (output_names=[\"logits\"])."


def test_a_fixed_batch_export_is_possible_on_request(tmp_path):
    model = make_model()
    x = np.random.default_rng(3).random((3, 16)).astype(np.float32)
    export_onnx(model, tmp_path / "fixed.onnx", x[:1], dynamic_batch=False)
    predict = onnx_predict(tmp_path / "fixed.onnx")
    assert predict(x[:1]).shape == (1, 5), "dynamic_batch=False freezes the batch size at the example's size (1)."
    try:
        predict(x)
    except Exception:
        return
    raise AssertionError("With dynamic_batch=False a batch of 3 must be refused: only add dynamic_axes when dynamic_batch is True.")
