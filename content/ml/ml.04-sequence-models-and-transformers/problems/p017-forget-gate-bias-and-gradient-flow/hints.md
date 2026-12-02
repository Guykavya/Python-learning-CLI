## Hint 1

The loss uses only the last output, so the gradient at input step `t` tells how much the loss "hears" from step `t`. Which axes of
`x.grad` (shape `(B, T, D)`) must the norm combine so that one number per time step is left?

## Hint 2

Seed first, then build the model, then draw `x`: the order fixes every random number, and the measured values depend on it. For the bias:
which quarter of a `4H` vector is the forget gate in PyTorch's order `i, f, g, o`?

## Hint 3

```text
set_forget_bias: H = lstm.hidden_size; with no_grad: bias_ih_l0[H:2H] = value; bias_hh_l0[H:2H] = 0
grad_ratio: manual_seed(seed); m = RNN or LSTM (D, H, batch_first); maybe set_forget_bias
            x = randn(B, T, D, requires_grad=True); out, _ = m(x); out[:, -1].sum().backward()
            g = x.grad.norm(dim=(0, 2)); return float(g[0] / g[-1])
```
