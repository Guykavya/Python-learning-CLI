# An RNN cell by hand

Chapter section 4.2. A recurrent network applies the same small cell at every step and carries a hidden state:

```
h_t = tanh(x_t W_ih^T + b_ih + h_(t-1) W_hh^T + b_hh)
```

with `x_t` of size `D`, `h_t` of size `H`, `W_ih` of shape `(H, D)` and `W_hh` of shape `(H, H)` (PyTorch's `weight_ih_l0` and
`weight_hh_l0`; it keeps **two** bias vectors, `bias_ih_l0` and `bias_hh_l0`, and adds both).

Write `rnn_forward(x, w_ih, w_hh, b_ih, b_hh, h0=None)` in `solution.py`:

- `x` is `(B, T, D)` (batch first). `h0` is the initial state `(B, H)`; when it is `None` start from zeros **in the dtype of `x`**
  (`x.new_zeros(...)`: the test runs in `float64`, and `torch.zeros` would make `float32`, which cannot be multiplied with float64
  weights).
- Return `(outputs, h_last)`: `outputs` is `(B, T, H)`, the state after every step; `h_last` is `(B, H)`, the state after the last step.

The test copies the weights of an `nn.RNN(D, H, batch_first=True)` in `float64` and compares with `atol=1e-10`.

Use only torch (no scikit-learn, SciPy or pandas: with torch loaded they do not fit in the runner's memory cap).

## Example

```python
torch.manual_seed(0)
rnn = nn.RNN(4, 6, batch_first=True).double()
x = torch.randn(3, 5, 4, dtype=torch.float64)
ours, h = rnn_forward(x, rnn.weight_ih_l0, rnn.weight_hh_l0, rnn.bias_ih_l0, rnn.bias_hh_l0)
theirs, h_n = rnn(x)
ours.shape, h.shape, h_n.shape          # (3, 5, 6), (3, 6), (1, 3, 6)  <- nn.RNN puts the layer axis first
torch.allclose(ours, theirs, atol=1e-10), torch.allclose(h, h_n[0], atol=1e-10)   # (True, True)
```
