import torch

from solution import pick_device, to_device


def test_pick_device_cuda_mps_cpu(monkeypatch):
    monkeypatch.setattr(torch.cuda, "is_available", lambda: True)
    monkeypatch.setattr(torch.backends.mps, "is_available", lambda: False)
    assert pick_device() == "cuda", "torch.cuda.is_available() returned True, so pick_device() must return 'cuda'."
    monkeypatch.setattr(torch.cuda, "is_available", lambda: False)
    assert pick_device() == "cpu", (
        "with no GPU at all pick_device() must return 'cpu'. Call torch.cuda.is_available() inside the function, not once at import.")
    monkeypatch.setattr(torch.backends.mps, "is_available", lambda: True)
    assert pick_device() == "mps", "with no CUDA but MPS (Apple GPU) available, return 'mps'."
    monkeypatch.setattr(torch.cuda, "is_available", lambda: True)
    assert pick_device() == "cuda", "CUDA comes first when both are available."


def test_single_tensor_moves():
    t = torch.ones(2, 2)
    out = to_device(t, "meta")
    assert isinstance(out, torch.Tensor) and out.device.type == "meta", "a plain tensor must be moved with .to(device)."
    assert t.device.type == "cpu", "the original tensor must stay where it was (.to returns a new tensor)."


def test_nested_containers():
    lengths = torch.tensor([3, 1])
    batch = {"x": torch.ones(2, 3), "meta": {"lengths": [lengths], "name": "train"}, "pair": (torch.zeros(1), 5)}
    out = to_device(batch, "meta")
    assert isinstance(out, dict) and set(out) == {"x", "meta", "pair"}, "a dict must stay a dict with the same keys."
    assert out["x"].device.type == "meta", "out['x'] did not move: tensors inside a dict must be moved."
    assert isinstance(out["meta"]["lengths"], list) and out["meta"]["lengths"][0].device.type == "meta", (
        "the tensor inside a list inside a dict did not move: recurse into dicts, lists and tuples at any depth.")
    assert out["meta"]["name"] == "train", "a string must come back unchanged."
    assert type(out["pair"]) is tuple, f"a tuple must stay a tuple, got {type(out['pair']).__name__}: rebuild it with tuple(...)."
    assert out["pair"][0].device.type == "meta" and out["pair"][1] == 5, "inside the tuple: tensor moved, the int 5 unchanged."
    assert batch["x"].device.type == "cpu" and batch["meta"]["lengths"][0] is lengths, (
        "to_device changed the input: build new containers instead of assigning into the old ones.")


def test_non_tensors_returned_as_is():
    marker = object()
    assert to_device(marker, "meta") is marker, "an object that is not a tensor or container must be returned unchanged."
    assert to_device(None, "meta") is None and to_device(3.5, "meta") == 3.5, "None and numbers are returned unchanged."
    out = to_device([torch.ones(1), [torch.ones(1), (torch.ones(1),)]], "meta")
    assert out[1][1][0].device.type == "meta", "three levels deep the tensor must move too."
