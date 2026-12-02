import io
import warnings

import torch
from torch import nn

from solution import quantise_model

warnings.filterwarnings("ignore")


def state_bytes(model):
    buf = io.BytesIO()
    torch.save(model.state_dict(), buf)
    return len(buf.getvalue())


def make_model():
    torch.manual_seed(1)
    return nn.Sequential(nn.Linear(64, 256), nn.ReLU(), nn.Linear(256, 10)).eval()


def test_the_file_is_at_least_three_times_smaller():
    model = make_model()
    q = quantise_model(model)
    ratio = state_bytes(model) / state_bytes(q)
    assert ratio >= 3.0, f"int8 weights should make the saved file about 3-4x smaller; yours is {ratio:.2f}x. Did you quantise the Linear layers (dtype=torch.qint8)?"


def test_outputs_stay_close_to_the_float_model():
    model = make_model()
    q = quantise_model(model)
    x = torch.rand(100, 64)
    with torch.inference_mode():
        diff = (model(x) - q(x)).abs().max().item()
    assert diff < 0.1, f"Largest output difference {diff:.3f} is too big for 8-bit weights; a wrong dtype or an untrained scale would do that."


def test_the_layers_are_really_dynamic_quantised_linear():
    q = quantise_model(make_model())
    assert "quantized.dynamic" in type(q[0]).__module__, f"Layer 0 is {type(q[0]).__module__}: expected a dynamic quantised Linear (torch.ao.nn.quantized.dynamic)."
    assert "quantized.dynamic" in type(q[2]).__module__, "Both Linear layers must be converted."
    assert isinstance(q[1], nn.ReLU), "The ReLU stays as it is."


def test_the_original_model_is_not_changed():
    model = make_model()
    before = [p.detach().clone() for p in model.parameters()]
    quantise_model(model)
    assert isinstance(model[0], nn.Linear) and type(model[0]) is nn.Linear, "The original model must still contain float Linear layers: do not quantise in place (inplace=False is the default)."
    assert all(torch.equal(a, b) for a, b in zip(before, model.parameters())), "The original weights must not change."


def test_predictions_agree_on_most_inputs():
    model = make_model()
    q = quantise_model(model)
    x = torch.rand(200, 64)
    with torch.inference_mode():
        same = (model(x).argmax(1) == q(x).argmax(1)).float().mean().item()
    assert same >= 0.95, f"Only {same:.0%} of the predicted classes agree with the float model; quantisation should rarely change a decision."
