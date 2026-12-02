- **`torch.zeros(B, H)` for the initial state**: `float32` zeros meet `float64` weights and PyTorch raises "expected m1 and m2 to have
  the same dtype". Use `x.new_zeros`.
- **`x[:, t] @ w_ih`** without the transpose: shape error `(B, D) @ (H, D)`; PyTorch stores weights as `(out, in)`.
- **Adding only one bias**: `nn.RNN` has two and adds both; the outputs differ by `b_hh`.
- **`torch.cat(outs)`** instead of `torch.stack(outs, dim=1)`: the result is `(B·T, H)` or `(B, T·H)`, not `(B, T, H)`.
- **Comparing `h_last` with `h_n`** directly: `h_n` is `(num_layers, B, H)`; take `h_n[0]`.
