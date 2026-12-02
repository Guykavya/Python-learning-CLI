## Approach

For `z = Σ_j w_j a_j` over `fan_in` inputs, `Var(z) = fan_in · Var(w) · E[a²]`. Keeping the signal's size from layer to layer needs
`fan_in · Var(w) ≈ 1`. ReLU sets half of its inputs to zero, so it halves `E[a²]`; He doubles the variance to compensate
(`2 / fan_in`). Xavier averages fan-in and fan-out so that the forward signal and the backward gradient are both kept roughly
balanced; it suits tanh and sigmoid, and is too small for ReLU (the signal halves in power at every layer).

## Code

```python
import math

import numpy as np


def init_weight(fan_in, fan_out, rule, rng):
    if rule == "he":
        std = math.sqrt(2 / fan_in)
    elif rule == "xavier":
        std = math.sqrt(2 / (fan_in + fan_out))
    elif rule == "small":
        std = 0.01
    else:
        raise ValueError(f"unknown rule {rule!r}: use 'he', 'xavier' or 'small'")
    return rng.normal(0.0, std, (fan_in, fan_out))
```

## Cost

`O(fan_in · fan_out)` random numbers.

## Another way

`rng.standard_normal((fan_in, fan_out)) * std` is the same distribution. The uniform versions draw from `[-a, a]` with
`a = sqrt(3) · std` (a uniform on `[-a, a]` has variance `a²/3`); PyTorch's `kaiming_uniform_` and `xavier_uniform_` do that.
