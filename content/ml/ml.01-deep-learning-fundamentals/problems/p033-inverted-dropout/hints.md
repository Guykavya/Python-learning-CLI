## Hint 1

What must `backward` know that only `forward` saw? Where can a method keep something for a later method call?

## Hint 2

The output of a kept value is `x / (1 − p)`, so `d out / d x` for it is `1/(1 − p)`; for a dropped value it is `0`. That is exactly
the stored mask.

## Hint 3

```text
__init__: check 0 <= p < 1 else ValueError; rng = default_rng(seed); mask = None
forward(x, train): if not train or p == 0: mask = None; return x
                   mask = (rng.random(x.shape) >= p) / (1 - p); return x * mask
backward(dout):    return dout if mask is None else dout * mask
```
