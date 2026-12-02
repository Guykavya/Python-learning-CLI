## Hint 1

Which call makes a tensor part of `state_dict` without making it a parameter? Which attribute of every `nn.Module` tells you whether
it is in train or eval mode?

## Hint 2

`self.register_buffer("mean", torch.zeros(dim))` in `__init__`. In `forward`, `if self.training:` update the buffer **in place**
inside `torch.no_grad()` (rebinding `self.mean = ...` to a new tensor that carries a graph is the trap).

## Hint 3

```text
__init__: register buffer "mean" = zeros(dim)
forward(x):
    if training:
        with no_grad: mean <- (1 - m) * mean + m * x.mean(0)   (in place)
    return x - mean
```
