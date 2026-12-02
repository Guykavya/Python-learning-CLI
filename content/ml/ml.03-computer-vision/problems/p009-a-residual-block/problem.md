# A residual block

Chapter section 4.3. A residual block outputs `relu(shortcut(x) + F(x))`, where `F` is a small stack of convolutions. If `F` has nothing
useful to add it only has to learn zero, and in the backward pass the gradient has a direct path through the `+`.

Write `class ResBlock(nn.Module)` with `ResBlock(c_in, c_out, stride=1)` in `solution.py`, exactly in the chapter's layout:

- `self.f`: `Conv2d(c_in, c_out, 3, stride=stride, padding=1, bias=False)` → `BatchNorm2d(c_out)` → `ReLU` →
  `Conv2d(c_out, c_out, 3, padding=1, bias=False)` → `BatchNorm2d(c_out)`, as one `nn.Sequential`.
- `self.shortcut`: `nn.Identity()` when the shape does not change (`stride == 1` and `c_in == c_out`); otherwise a **projection**,
  `nn.Sequential(Conv2d(c_in, c_out, 1, stride=stride, bias=False), BatchNorm2d(c_out))`, so that `x` and `F(x)` can be added.
- `forward(x)` returns `relu(self.shortcut(x) + self.f(x))`.

Use only torch (no scikit-learn, SciPy or pandas, M1).

## Example

```python
x = torch.randn(4, 16, 8, 8)
ResBlock(16, 16)(x).shape                                  # torch.Size([4, 16, 8, 8])
ResBlock(16, 32, stride=2)(x).shape                        # torch.Size([4, 32, 4, 4])
sum(p.numel() for p in ResBlock(16, 16).parameters())      # 4672
sum(p.numel() for p in ResBlock(16, 32, 2).parameters())   # 14528
```

With every convolution weight in `f` set to zero, `ResBlock(16, 16)` computes `relu(x)`: "do nothing" is trivial to represent.
