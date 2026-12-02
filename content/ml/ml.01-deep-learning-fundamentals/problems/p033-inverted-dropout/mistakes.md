- **No scaling, or scaling by `1 − p`.** The mean falls to `(1 − p)·x` (or lower) in training while evaluation sees full values.
  Symptom: "mean ..., expected 3.0 within 1%".
- **Drawing a new mask in `backward`.** The gradient then flows through units that were dropped in the forward pass. Symptom: "the
  gradient of a dropped unit must be 0".
- **Dropping with probability `1 − p`** (`rng.random(...) < p` keeps `p`): the zero share is wrong for every `p` except 0.5.
- **Leaving dropout on at evaluation time.** The chapter measured it: predictions with dropout on disagreed between runs and the
  accuracy fell from 0.900 to 0.808.
- **Making the generator in `forward`**: every call then gets the same mask.
- **`x *= mask`**: changes the caller's array.
