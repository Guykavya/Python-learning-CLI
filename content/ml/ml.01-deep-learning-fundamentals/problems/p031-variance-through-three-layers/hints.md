## Hint 1

Work one layer at a time and keep `q` from the previous line. For the first layer, `std²` is simply `2 / 100`: you never need the
square root itself.

## Hint 2

Layer 2: `200 · 0.05² · 0.5 = 200 · 0.0025 · 0.5`. Layer 3: Xavier with `fan_in = 50`, `fan_out = 150` gives `std² = 2/200`. For the
`rms`, `sqrt(0.25) = 0.5` and `sqrt(0.125) = 0.35355...`. The verdict is decided by `q`, not by the factor.
