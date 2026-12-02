## Walk-through

**Symmetric on `a`**: `scale = 3 / 127 = 0.023622`. `a / scale = [0, 25.40, 50.80, 127]`, rounded `[0, 25, 51, 127]`. Back:
`25 * 0.023622 = 0.5906`, `51 * 0.023622 = 1.2047`, so `0.0000 0.5906 1.2047 3.0000`.

**Affine on `a`**: `scale = 3 / 255 = 0.011765`; the minimum is 0 so `zero_point = 0`. `a / scale = [0, 51, 102, 255]` exactly. Back:
the original values, `0.0000 0.6000 1.2000 3.0000`.

**Affine on `b = [-1, 0, 0.4, 2]`**: the range is `2 - (-1) = 3`, so the scale is again `0.011765`. The zero point is
`round(1.0 / 0.011765) = 85`. `b / scale = [-85, 0, 34, 170]`, plus the zero point: `[0, 85, 119, 255]`. Back: `(q - 85) * scale`, the original values.
The integer 85 is the one that means 0.0.

**Last line**: `0.023622 / 0.011765 = 2.01`.

## The lesson

Symmetric int8 wastes the negative half of its codes on data that has no negative values: only integers 0 to 127 are used, so the step
is twice as big (the ratio 2.01) and the errors (0.0094 and 0.0047 here) are twice as large for the same 8 bits. Affine quantisation
moves the grid with a **zero point** and uses all 256 codes between the minimum and the maximum. That is why activations after a ReLU are
usually quantised with an affine scheme, and weights (centred on 0) with a symmetric one. The price: the zero point must be stored, and
the arithmetic needs a subtraction.
