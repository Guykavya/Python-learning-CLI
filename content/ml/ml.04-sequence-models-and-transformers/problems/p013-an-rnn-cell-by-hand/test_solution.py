import torch
from torch import nn

from solution import rnn_forward


def make(D, H, seed):
    torch.manual_seed(seed)
    return nn.RNN(D, H, batch_first=True).double()


def weights(rnn):
    return rnn.weight_ih_l0, rnn.weight_hh_l0, rnn.bias_ih_l0, rnn.bias_hh_l0


def test_shapes():
    rnn = make(4, 6, 0)
    out, h = rnn_forward(torch.randn(3, 5, 4, dtype=torch.float64), *weights(rnn))
    assert tuple(out.shape) == (3, 5, 6), f"outputs must be (B, T, H) = (3, 5, 6), got {tuple(out.shape)}."
    assert tuple(h.shape) == (3, 6), f"the last state must be (B, H) = (3, 6), got {tuple(h.shape)}."
    assert out.dtype == torch.float64, "keep the dtype of x: start from x.new_zeros, not torch.zeros."


def test_equals_nn_rnn_in_float64():
    for seed, (B, T, D, H) in enumerate([(3, 5, 4, 6), (2, 9, 3, 8), (1, 1, 5, 2)]):
        rnn = make(D, H, seed)
        x = torch.randn(B, T, D, dtype=torch.float64)
        with torch.no_grad():
            ours, h = rnn_forward(x, *weights(rnn))
            theirs, h_n = rnn(x)
        torch.testing.assert_close(ours, theirs, atol=1e-10, rtol=0, msg=(
            "outputs differ from nn.RNN: h_t = tanh(x_t W_ih^T + b_ih + h_(t-1) W_hh^T + b_hh), both biases, from h_0 = 0."))
        torch.testing.assert_close(h, h_n[0], atol=1e-10, rtol=0, msg="the last state must equal nn.RNN's h_n[0].")
        torch.testing.assert_close(ours[:, -1], h, atol=0, rtol=0, msg="the last output step is the last hidden state.")


def test_uses_the_initial_state():
    rnn = make(3, 4, 7)
    x = torch.randn(2, 6, 3, dtype=torch.float64)
    h0 = torch.randn(2, 4, dtype=torch.float64)
    with torch.no_grad():
        ours, h = rnn_forward(x, *weights(rnn), h0=h0)
        theirs, h_n = rnn(x, h0[None])
    torch.testing.assert_close(ours, theirs, atol=1e-10, rtol=0, msg="with h0 given, start the recurrence from h0, not from zeros.")


def test_gradients_flow_through_the_loop():
    rnn = make(3, 4, 3)
    x = torch.randn(2, 5, 3, dtype=torch.float64, requires_grad=True)
    out, _ = rnn_forward(x, *weights(rnn))
    out[:, -1].sum().backward()
    assert x.grad[:, 0].abs().sum() > 0, "the last output must depend on the first input: carry h from step to step."
