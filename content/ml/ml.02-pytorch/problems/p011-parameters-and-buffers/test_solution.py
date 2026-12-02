import torch
from torch import nn

from solution import RunningMean


def test_buffer_not_parameter():
    m = RunningMean(3)
    assert list(m.parameters()) == [], "RunningMean has no trainable parameters: the mean is a BUFFER, not an nn.Parameter."
    assert "mean" in dict(m.named_buffers()), "register the running mean with self.register_buffer('mean', torch.zeros(dim))."
    assert list(m.state_dict()) == ["mean"], (
        f"state_dict should hold exactly ['mean'], got {list(m.state_dict())}: a plain tensor attribute is not saved; a buffer is.")
    assert torch.equal(m.mean, torch.zeros(3)), "the buffer starts at zeros of shape (dim,)."


def test_example_train_update():
    m = RunningMean(2, momentum=0.5)
    out = m(torch.tensor([[2.0, 4.0], [4.0, 8.0]]))
    assert torch.allclose(m.mean, torch.tensor([1.5, 3.0])), (
        f"after one train step mean should be 0.5*0 + 0.5*[3, 6] = [1.5, 3.0], got {m.mean.tolist()}: (1 - momentum) * old + momentum * batch mean.")
    assert torch.allclose(out, torch.tensor([[0.5, 1.0], [2.5, 5.0]])), (
        f"forward should return x - mean with the UPDATED mean, got {out.tolist()}.")
    m(torch.tensor([[0.0, 0.0], [0.0, 0.0]]))
    assert torch.allclose(m.mean, torch.tensor([0.75, 1.5])), f"second update: 0.5*[1.5, 3] + 0.5*[0, 0] = [0.75, 1.5], got {m.mean.tolist()}."


def test_eval_mode_does_not_update():
    m = RunningMean(2, momentum=0.5)
    m(torch.tensor([[2.0, 4.0], [4.0, 8.0]]))
    m.eval()
    out = m(torch.tensor([[10.0, 10.0]]))
    assert torch.allclose(m.mean, torch.tensor([1.5, 3.0])), (
        f"in eval mode the buffer must not change, got {m.mean.tolist()}: check self.training before updating.")
    assert torch.allclose(out, torch.tensor([[8.5, 7.0]])), f"eval forward still returns x - mean, got {out.tolist()}."


def test_no_graph_on_buffer_and_gradient_flows_to_input():
    m = RunningMean(3)
    x = torch.randn(5, 3, requires_grad=True)
    out = m(x)
    assert not m.mean.requires_grad and m.mean.grad_fn is None, (
        "the buffer now carries a graph: update it under torch.no_grad() (or from x.mean(0).detach()).")
    out.sum().backward()
    assert x.grad is not None, "the output must still depend on x so gradients reach the input."
    m(torch.randn(5, 3, requires_grad=True)).sum().backward()


def test_buffer_moves_and_reloads():
    m = RunningMean(2, momentum=0.5)
    m(torch.tensor([[2.0, 4.0], [4.0, 8.0]]))
    m.double()
    assert m.mean.dtype == torch.float64, "m.double() did not convert the mean: only registered buffers are converted by .double()/.to()."
    fresh = RunningMean(2)
    fresh.load_state_dict(m.state_dict())
    assert torch.allclose(fresh.mean.double(), torch.tensor([1.5, 3.0], dtype=torch.float64)), (
        "load_state_dict should restore the running mean: it must be in state_dict as a buffer named 'mean'.")
    wrapped = nn.Sequential(nn.Identity(), RunningMean(4))
    assert "1.mean" in wrapped.state_dict(), "inside a Sequential the buffer must appear as '1.mean' in the parent's state_dict."
