# An LSTM cell by hand

Chapter section 5.1. An LSTM keeps a cell state `c` next to the hidden state `h` and controls it with gates:

```
gates = x_t W_ih^T + b_ih + h_(t-1) W_hh^T + b_hh          (B, 4H): all four gates in one product
i = σ(gates[:, 0:H])      input gate                  how much new information to write
f = σ(gates[:, H:2H])     forget gate                 how much of the old cell to keep
g = tanh(gates[:, 2H:3H]) candidate                   the new information
o = σ(gates[:, 3H:4H])    output gate                 how much of the cell to expose
c_t = f ⊙ c_(t-1) + i ⊙ g
h_t = o ⊙ tanh(c_t)
```

**PyTorch stacks the gates in the order `i, f, g, o`** in `weight_ih_l0` `(4H, D)`, `weight_hh_l0` `(4H, H)` and the two biases `(4H,)`.

Write `lstm_forward(x, w_ih, w_hh, b_ih, b_hh, state=None)` in `solution.py`:

- `x` is `(B, T, D)`; `state` is `None` (start from zeros in `x`'s dtype) or a tuple `(h0, c0)` of two `(B, H)` tensors.
- Return `(outputs, (h_last, c_last))`: `outputs` `(B, T, H)`, and the final hidden and cell states, each `(B, H)`.

The test copies the weights of an `nn.LSTM(D, H, batch_first=True)` in `float64` and compares with `atol=1e-10`, with and without an
initial state.

Use only torch (no scikit-learn, SciPy or pandas: with torch loaded they do not fit in the runner's memory cap).

## Example

```python
torch.manual_seed(0)
lstm = nn.LSTM(4, 6, batch_first=True).double()
x = torch.randn(3, 7, 4, dtype=torch.float64)
out, (h, c) = lstm_forward(x, lstm.weight_ih_l0, lstm.weight_hh_l0, lstm.bias_ih_l0, lstm.bias_hh_l0)
t_out, (t_h, t_c) = lstm(x)
out.shape, h.shape, c.shape                        # (3, 7, 6), (3, 6), (3, 6)
torch.allclose(out, t_out, atol=1e-10), torch.allclose(c, t_c[0], atol=1e-10)   # (True, True)
```
