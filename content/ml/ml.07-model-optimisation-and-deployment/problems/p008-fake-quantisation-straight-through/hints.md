## Hint 1

What should `backward` return so that the gradient flows as if the layer were not there? Look at its parameter `grad_out`.

## Hint 2

`fake_quant_weight`: compute the scale **per row** (a column vector with `keepdim=True`), divide, round with `RoundSTE.apply` (not `torch.round`),
clamp to `[-qmax, qmax]`, and multiply by the scale again. Why `weight.detach()` for the scale?

## Hint 3

```text
forward(ctx, x):        return torch.round(x)
backward(ctx, grad_out): return grad_out
fake_quant_weight(w, bits):
    qmax = 2 ** (bits - 1) - 1
    scale = w.detach().abs().amax(dim=1, keepdim=True) / qmax
    return clamp(RoundSTE.apply(w / scale), -qmax, qmax) * scale
QATLinear.forward(x):   return F.linear(x, fake_quant_weight(self.linear.weight, self.bits), self.linear.bias)
```
