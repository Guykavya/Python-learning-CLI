# Forget-gate bias and gradient flow

Chapter sections 4.3 and 5.2. Measure how much gradient reaches the **first** step of a long sequence when the loss depends only on the
**last** output, for a plain RNN and an LSTM with and without the forget-gate bias trick.

Write two functions in `solution.py`:

- `set_forget_bias(lstm, value)`: for an `nn.LSTM` with hidden size `H` (`lstm.hidden_size`), set `bias_ih_l0[H:2H] = value` and
  `bias_hh_l0[H:2H] = 0` inside `torch.no_grad()`. (PyTorch stacks the gates `i, f, g, o`, so the forget gate is the **second** quarter.)
  Leave every other value unchanged.
- `grad_ratio(cell, seed=0, forget_bias=None, T=80, D=8, H=32, B=16)`, in this order:
  1. `torch.manual_seed(seed)`;
  2. build `nn.RNN(D, H, batch_first=True)` when `cell == "rnn"`, otherwise `nn.LSTM(D, H, batch_first=True)`; if `forget_bias` is not
     `None`, call `set_forget_bias`;
  3. `x = torch.randn(B, T, D, requires_grad=True)`; run the model; backpropagate `out[:, -1].sum()`;
  4. `g = x.grad.norm(dim=(0, 2))` is one norm per time step; return `g[0] / g[T-1]` as a Python float.

The test checks on seeds 0, 1 and 2 that an LSTM with forget bias 1 keeps **more than 100,000 times** the plain RNN's ratio. (Measured:
RNN about 2e-22 to 4e-22, LSTM about 2e-17 to 6e-17, LSTM with forget bias 1 about 2e-7 to 4e-7.)

Use only torch (no scikit-learn, SciPy or pandas: with torch loaded they do not fit in the runner's memory cap).

## Example

```python
grad_ratio("rnn", seed=0)                     # about 2.5e-22
grad_ratio("lstm", seed=0)                    # about 6.3e-17
grad_ratio("lstm", seed=0, forget_bias=1.0)   # about 1.7e-07
```
