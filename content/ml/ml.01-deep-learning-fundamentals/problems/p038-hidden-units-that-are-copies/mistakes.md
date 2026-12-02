- **Comparing rows of `W`** (one per input) instead of columns (one per unit). Symptom: the constant-initialisation test counts the
  wrong things.
- **Counting pairs** instead of units: six identical units give 15 pairs, not 6.
- **Letting a unit match itself**, so every unit counts and the answer is always `H`.
- **Ignoring the bias**: two units with equal weights but different biases compute different functions.
- **Exact `==` without a tolerance**: fine for exact copies, but numbers that differ only by rounding (1e-12) are copies for all
  practical purposes.
