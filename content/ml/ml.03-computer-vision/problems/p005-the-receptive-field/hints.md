## Hint 1

Why does the second `3x3` layer add 2 pixels to the field, but a `3x3` layer after a stride-2 layer adds 4? What does one step between
neighbouring units of the current layer correspond to in the input?

## Hint 2

Unpack each tuple with a default dilation: `k, s, d = (layer + (1,))[:3]`. The effective kernel `d·(k - 1) + 1` takes the place of
`k` in the update; the stride updates `jump` **after** `rf` has been updated.

## Hint 3

```text
rf, jump = 1, 1
for each layer (k, s, d=1):
    k_eff = d * (k - 1) + 1
    rf += (k_eff - 1) * jump
    jump *= s
return rf
```
