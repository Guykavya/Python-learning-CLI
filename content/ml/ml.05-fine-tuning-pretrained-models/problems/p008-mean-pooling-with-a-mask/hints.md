## Hint 1

Shapes: `mask` is `(B, T)`, `hidden` is `(B, T, C)`. How do you make the mask multiply every channel of a position? (`mask[..., None]`
or `mask.unsqueeze(-1)`.)

## Hint 2

Multiply, then sum over the time dimension (`dim=1`). The divisor is the number of real tokens per row, `mask.sum(1, keepdim=True)`,
as a float, at least 1.

## Hint 3

```text
m = mask.to(hidden.dtype).unsqueeze(-1)            # (B, T, 1)
return (hidden * m).sum(1) / m.sum(1).clamp(min=1)  # (B, C)
```
