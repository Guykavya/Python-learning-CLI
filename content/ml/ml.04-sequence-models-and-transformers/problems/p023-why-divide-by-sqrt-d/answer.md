## Model answer

**1. The variance grows with d.** Each term `q_i k_i` has mean `E[q_i] E[k_i] = 0` and variance `E[q_i²] E[k_i²] = 1`. The `d` terms are
independent, so their sum has mean 0 and **variance `d`**, standard deviation `√d`. The table agrees: 1.98 ≈ √4 = 2, 7.95 ≈ √64 = 8,
32.30 ≈ √1024 = 32. Dividing by `√d` brings the standard deviation back to about 1 for every `d` (0.99, 0.99, 1.01).

**2. Saturation.** A softmax exponentiates: a gap of 30 between two scores is a factor of `e^30 ≈ 10^13` between their weights. With
std 32 the largest score in a row of 16 is usually far above the others, so the row is almost one-hot: mean max weight 0.965, entropy
0.086 (out of 2.773). The layer has stopped **averaging**: each query copies one value instead of mixing information from several
positions. Scaled, every `d` behaves like the healthy `d = 4` case (max weight about 0.25, entropy about 2.35).

**3. Saturation kills the gradient.** The derivative of a softmax is `∂p_i/∂s_j = p_i (δ_ij - p_j)`. If one `p` is close to 1 and
the rest close to 0, every entry is close to 0: `p_i(1 - p_i) ≈ 0` on the diagonal and `p_i p_j ≈ 0` elsewhere. The scores, and so
`W_q` and `W_k`, then receive almost no gradient: the same vanishing problem as a saturated sigmoid or tanh. Training stalls, or
the attention pattern is frozen at whatever it was at initialisation.

**4. √d, not d.** The standard deviation grows like `√d`, so dividing by `√d` exactly undoes it. Dividing by `d` would leave a standard
deviation of `√d / d = 1/√d`, about 0.03 at `d = 1024`: every score nearly equal, the softmax nearly **uniform** (entropy close to
`ln 16`), so attention could not focus at all at the start, and its gradient would be small for the opposite reason.

**5. "Let the weights learn it."** Learning needs gradients, and at initialisation the unscaled layer is already saturated, which is
exactly when the gradient that would shrink `W_q` and `W_k` is tiny. The scaling is free, keeps the scores' variance independent of
the width, and so lets the same initialisation and learning rate work for every head size. Relying on learning would make wide heads
train badly from the very first step.

**Checklist: your answer should mention**
- [ ] ★ `q · k` has mean 0 and **variance d**, so std `√d` (checked against 2, 8, 32 in the table)
- [ ] large scores make the softmax **saturate** to nearly one-hot (max weight 0.965, entropy 0.086)
- [ ] ★ a saturated softmax has a **near-zero gradient** (`p_i(δ_ij - p_j)`), so `W_q`, `W_k` stop learning
- [ ] dividing by `√d` restores **unit variance** for every `d`
- [ ] dividing by `d` would make the softmax nearly **uniform**
- [ ] scaling matters most **at initialisation**, before learning could fix anything

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
