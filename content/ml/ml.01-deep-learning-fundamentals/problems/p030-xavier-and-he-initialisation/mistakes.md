- **Passing the variance as `scale`.** `rng.normal(0, 2/fan_in, ...)` gives a standard deviation that is far too small, and the
  signal vanishes. Symptom: "std ... expected ..." and the He test fails.
- **He with `fan_out`.** Only visible when the layer is not square: the 500 × 1500 case fails.
- **Making a new generator inside the function** (`default_rng(0)`): every layer then gets the same matrix, and the same caller
  cannot control the randomness.
- **Thinking Xavier is "the safe default" for ReLU.** The chapter's table and the third test show it decays by about √2 per layer.
