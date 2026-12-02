import pytest
import torch

from solution import MLP, load, save


def test_file_holds_only_the_state_dict(tmp_path):
    m = MLP([8, 6, 3])
    path = tmp_path / "m.pt"
    save(m, path)
    try:
        obj = torch.load(path, weights_only=True)
    except Exception as e:
        pytest.fail(f"torch.load(path, weights_only=True) failed ({type(e).__name__}): the file holds a pickled object. "
                    "Save model.state_dict(), not the model.")
    assert isinstance(obj, dict), f"the file should hold the state_dict (a dict), got {type(obj).__name__}."
    assert list(obj) == list(m.state_dict()), f"the saved keys should be the model's state_dict keys {list(m.state_dict())}, got {list(obj)}."


def test_round_trip_same_predictions(tmp_path):
    torch.manual_seed(0)
    m = MLP([64, 32, 10])
    path = tmp_path / "mlp.pt"
    save(m, path)
    m2 = load(path, [64, 32, 10])
    x = torch.randn(20, 64)
    m.eval()
    with torch.no_grad():
        assert torch.equal(m(x), m2(x)), "the reloaded model gives different outputs: load_state_dict the saved tensors into MLP(sizes)."
    assert not m2.training, "load must return the model in eval mode (model.eval()), ready for predictions."


def test_wrong_architecture_raises_valueerror_naming_sizes(tmp_path):
    path = tmp_path / "mlp.pt"
    save(MLP([64, 32, 10]), path)
    with pytest.raises(ValueError) as info:
        load(path, [64, 16, 10])
    assert "[64, 16, 10]" in str(info.value), (
        f"the message should name the architecture you tried, [64, 16, 10]; got {str(info.value)!r}.")
    with pytest.raises(ValueError):
        load(path, [64, 32, 32, 10])


def test_load_does_not_depend_on_the_old_object(tmp_path):
    torch.manual_seed(1)
    m = MLP([5, 4, 2])
    path = tmp_path / "a.pt"
    save(m, path)
    with torch.no_grad():
        for p in m.parameters():
            p.add_(1.0)
    m2 = load(path, [5, 4, 2])
    assert not torch.equal(m2.net[0].weight, m.net[0].weight), "the loaded weights must be the SAVED ones, not the live model's."
