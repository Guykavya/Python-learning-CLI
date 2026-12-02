- **`/` instead of `//` in step decay.** The rate then decays smoothly (`0.5 ** (29/30)`), not in steps. Symptom: "step_decay(29) is still 0.1".
- **Warm-up starting at 0** (`lr0 * t / warm`). Step 0 then does no learning at all, and step `warm − 1` never reaches `lr0`.
  Symptom: "step 0 of the warm-up is lr0 / warm, not 0".
- **Cosine after warm-up on the wrong clock** (`cosine(t, T, lr0)`). The rate jumps down at the end of warm-up and does not reach 0 at `T`.
  Symptom: "the first step after warm-up starts the cosine at lr0".
- **Scaling `lr_min` too** (`0.5 * lr0 * (1 + cos) + lr_min`). Then `cosine(0)` is `lr0 + lr_min`. Symptom: "halfway, the rate is (lr0 + lr_min) / 2".
