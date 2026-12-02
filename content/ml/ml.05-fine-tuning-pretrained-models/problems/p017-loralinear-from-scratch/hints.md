## Hint 1

`nn.Linear(d_in, d_out).weight` has shape `(d_out, d_in)`, and `layer.in_features`, `layer.out_features` give the sizes. Which shapes
must `A` and `B` have so that `B @ A` has the shape of `W`?

## Hint 2

Parameters created with `nn.Parameter(...)` and assigned as attributes are registered automatically and trainable. The base's
parameters must be switched off explicitly. Why is `∂loss/∂A` zero while `B = 0`?

## Hint 3

```text
merged: lin = nn.Linear(d_in, d_out, bias=base.bias is not None)
        with torch.no_grad(): lin.weight.copy_(base.weight + scale * B @ A); if bias: lin.bias.copy_(base.bias)
```
