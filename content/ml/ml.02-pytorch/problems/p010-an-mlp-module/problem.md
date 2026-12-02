# An MLP module

Chapter section 3.1. Assigning an `nn.Module` as an attribute **registers** it, so `parameters()`, `state_dict()`, `.to()`, `.train()`
and `.eval()` find it. A plain Python list of layers is **not** registered: the model still runs, but the optimiser sees no parameters.

Write `class MLP(nn.Module)` with `MLP(sizes, dropout=0.0)`:

- `sizes` like `[64, 32, 16, 10]`: one `nn.Linear` between each pair of neighbouring sizes.
- After every Linear **except the last**: `nn.ReLU()`, then `nn.Dropout(dropout)` **only if** `dropout > 0`.
- `forward(x)` takes `(N, sizes[0])` and returns raw scores (logits) of shape `(N, sizes[-1])`: no activation at the end.
- All layers must be registered (an `nn.Sequential` or an `nn.ModuleList` does this).

## Example

```python
torch.manual_seed(0)
m = MLP([64, 32, 16, 10])
sum(p.numel() for p in m.parameters())      # 2778   (64*32+32 + 32*16+16 + 16*10+10)
m(torch.randn(5, 64)).shape                 # torch.Size([5, 10])
sum(isinstance(l, nn.Dropout) for l in MLP([4, 8, 2], dropout=0.5).modules())   # 1
```
