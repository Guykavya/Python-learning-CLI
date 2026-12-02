import pytest
import torch
from torch import nn

from solution import grad_ratio, set_forget_bias


def test_set_forget_bias_touches_only_the_forget_slice():
    torch.manual_seed(0)
    m = nn.LSTM(3, 4, batch_first=True)
    before_ih, before_hh = m.bias_ih_l0.detach().clone(), m.bias_hh_l0.detach().clone()
    set_forget_bias(m, 2.5)
    assert torch.all(m.bias_ih_l0[4:8] == 2.5), "bias_ih_l0[H:2H] (the forget gate, second quarter of i, f, g, o) must be set to the value."
    assert torch.all(m.bias_hh_l0[4:8] == 0.0), "bias_hh_l0[H:2H] must be 0, so the total forget bias is exactly the value."
    for name, now, old in (("bias_ih_l0", m.bias_ih_l0, before_ih), ("bias_hh_l0", m.bias_hh_l0, before_hh)):
        keep = torch.cat([now[:4], now[8:]]).detach()
        assert torch.equal(keep, torch.cat([old[:4], old[8:]])), f"{name}: only the slice [H:2H] may change."


def test_ratio_is_a_small_positive_float():
    r = grad_ratio("rnn", seed=0, T=20)
    assert isinstance(r, float), "return a Python float (.item())."
    assert 0 < r < 1, f"got {r}: with a loss on the last output, the first step gets far less gradient than the last one."


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_forget_bias_keeps_the_gradient_alive(seed):
    rnn = grad_ratio("rnn", seed=seed)
    lstm = grad_ratio("lstm", seed=seed)
    lstm_fb = grad_ratio("lstm", seed=seed, forget_bias=1.0)
    assert rnn < 1e-15, f"seed {seed}: plain RNN ratio {rnn:.2e}; after 80 steps it should have vanished (about 1e-22)."
    assert lstm_fb > 1e5 * rnn, (
        f"seed {seed}: LSTM with forget bias 1 gives {lstm_fb:.2e}, plain RNN {rnn:.2e}. Expected over 1e5 times more: check that the "
        "bias goes into the forget slice [H:2H] and that the loss uses only out[:, -1].")
    assert lstm_fb > 1e3 * lstm, f"seed {seed}: forget bias 1 ({lstm_fb:.2e}) must beat the default LSTM ({lstm:.2e}) by orders of magnitude."
