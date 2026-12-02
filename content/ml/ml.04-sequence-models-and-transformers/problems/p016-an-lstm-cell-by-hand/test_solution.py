import torch
from torch import nn

from solution import lstm_forward


def make(D, H, seed):
    torch.manual_seed(seed)
    return nn.LSTM(D, H, batch_first=True).double()


def weights(m):
    return m.weight_ih_l0, m.weight_hh_l0, m.bias_ih_l0, m.bias_hh_l0


def test_shapes():
    m = make(4, 6, 0)
    out, (h, c) = lstm_forward(torch.randn(3, 7, 4, dtype=torch.float64), *weights(m))
    assert tuple(out.shape) == (3, 7, 6), f"outputs must be (B, T, H) = (3, 7, 6), got {tuple(out.shape)}."
    assert tuple(h.shape) == (3, 6) and tuple(c.shape) == (3, 6), "h_last and c_last must both be (B, H)."


def test_equals_nn_lstm_in_float64():
    for seed, (B, T, D, H) in enumerate([(3, 7, 4, 6), (2, 12, 5, 3), (1, 1, 2, 4)]):
        m = make(D, H, seed)
        x = torch.randn(B, T, D, dtype=torch.float64)
        with torch.no_grad():
            out, (h, c) = lstm_forward(x, *weights(m))
            t_out, (t_h, t_c) = m(x)
        torch.testing.assert_close(out, t_out, atol=1e-10, rtol=0, msg=(
            "outputs differ from nn.LSTM. Check the gate order i, f, g, o (chunk(4, dim=1)), sigmoid on i, f, o, tanh on g, "
            "c = f*c + i*g and h = o*tanh(c)."))
        torch.testing.assert_close(h, t_h[0], atol=1e-10, rtol=0, msg="h_last must equal nn.LSTM's h_n[0].")
        torch.testing.assert_close(c, t_c[0], atol=1e-10, rtol=0, msg="c_last must equal nn.LSTM's c_n[0]: return the cell state, not h.")


def test_uses_the_initial_state():
    m = make(3, 5, 4)
    x = torch.randn(2, 6, 3, dtype=torch.float64)
    h0, c0 = torch.randn(2, 5, dtype=torch.float64), torch.randn(2, 5, dtype=torch.float64)
    with torch.no_grad():
        out, (h, c) = lstm_forward(x, *weights(m), state=(h0, c0))
        t_out, (t_h, t_c) = m(x, (h0[None], c0[None]))
    torch.testing.assert_close(out, t_out, atol=1e-10, rtol=0, msg="with state=(h0, c0) start from those, not from zeros.")
    torch.testing.assert_close(c, t_c[0], atol=1e-10, rtol=0, msg="the final cell state must match with an initial state too.")


def test_forget_gate_is_the_second_quarter():
    m = make(2, 3, 5)
    with torch.no_grad():
        m.bias_ih_l0.zero_(); m.bias_hh_l0.zero_(); m.weight_ih_l0.zero_(); m.weight_hh_l0.zero_()
        m.bias_ih_l0[0:3] = 30.0          # input gate fully open
        m.bias_ih_l0[3:6] = -30.0         # forget gate fully closed
        m.bias_ih_l0[6:9] = 30.0          # candidate g = tanh(30) = 1
        m.bias_ih_l0[9:12] = 30.0         # output gate open
    x = torch.zeros(1, 4, 2, dtype=torch.float64)
    _, (h, c) = lstm_forward(x, *weights(m))
    assert torch.allclose(c, torch.ones(1, 3, dtype=torch.float64), atol=1e-9), (
        f"got c = {c.tolist()}: with i = 1, f = 0, g = 1 the cell must be exactly 1 after every step. Check which quarter is which gate.")
