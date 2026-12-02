# `LoRALinear` from scratch

Chapter section 6.2. LoRA keeps a pretrained `nn.Linear` with weight `W` (shape `(d_out, d_in)`) frozen and learns a low-rank update:

```
output = W x + b + (alpha / r) · B (A x)        A: (r, d_in), random     B: (d_out, r), ZERO at the start
```

Write `class LoRALinear(nn.Module)` with `__init__(self, base, r=8, alpha=16, dropout=0.0)`:

- keep the given layer as `self.base` and **freeze** its parameters (`requires_grad = False`);
- `self.r = r`, `self.scale = alpha / r`;
- `self.A`: an `nn.Parameter` of shape `(r, d_in)` initialised with `nn.init.kaiming_uniform_(A, a=math.sqrt(5))` (the initialisation
  of `nn.Linear`); `self.B`: an `nn.Parameter` of zeros, shape `(d_out, r)`;
- `self.drop = nn.Dropout(dropout)`, applied to the input of the low-rank path only;
- `forward(x) = base(x) + (drop(x) @ A.T @ B.T) * scale`;
- `merged()`: return a **new** plain `nn.Linear` whose weight is `W + scale · B @ A` and whose bias is the base's bias (or no bias if
  the base has none). It gives the same outputs, and inference then costs exactly as much as the original layer.

The tests check: at initialisation the output equals the base layer's; only `A` and `B` are trainable, `r · (d_in + d_out)` numbers;
after one backward pass `A`'s gradient is exactly zero and `B`'s is not (why? see the chapter); `merged()` agrees with `forward`
(`atol=1e-5`) also for a base without bias, and does not change the LoRA layer. Use only torch.

## Example

```python
torch.manual_seed(0)
base = nn.Linear(6, 4)
lora = LoRALinear(base, r=2, alpha=4)
x = torch.randn(3, 6)
torch.equal(lora(x), base(x))                                        # True: B = 0
sum(p.numel() for p in lora.parameters() if p.requires_grad)          # 20 = 2 * (6 + 4)
```
