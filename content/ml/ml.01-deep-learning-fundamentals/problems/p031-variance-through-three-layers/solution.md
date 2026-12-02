## Walk-through

1. `input: q 1.000`.
2. He, ReLU: `factor = 100 · (2/100) · 0.5 = 1.000`; `q = 1.000`, `rms = 1.000`, between 0.5 and 2: **healthy**. He's factor 2 exactly
   cancels the ReLU's 0.5.
3. std 0.05, ReLU: `factor = 200 · 0.0025 · 0.5 = 0.250`; `q = 0.250`, `rms = 0.500`, below 0.5: **shrinking**.
4. Xavier, linear: `std² = 2/(50 + 150) = 0.01`, `factor = 50 · 0.01 · 1 = 0.500`; `q = 0.125`, `rms = 0.354`: **shrinking**.
5. A healthy layer 2 needs `200 · std² · 0.5 = 1`, so `std = sqrt(1/100) = 0.100` (which is exactly He for `fan_in = 200`).

## The lesson

Each layer multiplies the signal's size by its own factor, so the factors **multiply** through depth: two layers at 0.25 and 0.5
already lose 87.5% of the signal power, and twenty such layers would leave nothing. Xavier keeps the factor at 1 only when
`fan_in = fan_out`; with a 50 → 150 layer it trades forward size against the backward gradient. This is why a deep stack needs the
rule that matches its activation and shape.
