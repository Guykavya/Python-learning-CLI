## Approach

Walk the stack from the input upwards. A layer with an effective kernel of `k_eff` units of the previous layer widens the field by
`k_eff - 1` of those units, and one unit of the previous layer is `jump` input pixels apart from the next. Its stride multiplies the
spacing for every later layer. Dilation only changes how wide the kernel is, `d·(k - 1) + 1`, not the spacing of the outputs.

## Code

```python
def receptive_field_formula(layers):
    rf, jump = 1, 1
    for layer in layers:
        k, s = layer[0], layer[1]
        d = layer[2] if len(layer) > 2 else 1
        k_eff = d * (k - 1) + 1
        rf += (k_eff - 1) * jump
        jump *= s
    return rf
```

## Complexity

O(L) for L layers.

## Another way

Work backwards from the output: a field of `r` units at layer `l` covers `(r - 1)·s + k_eff` units of layer `l - 1`. Starting from `r = 1`
at the top and applying this down to the input gives the same number; it is the form you use to ask "which input pixels does this one
unit see?" for a particular position.

The measurement in the test uses **average** pooling and positive weights on purpose: with max pooling the gradient flows only to the
winning pixel of each window, so the measured region can be smaller than the formula (the chapter's caution in section 2.4).
