## Model answer

**1. Low rank.** Fine-tuning changes a pretrained matrix `W` by `ΔW`. The hypothesis: for adapting to one task, `ΔW` has (nearly) low
rank: the model needs to change its behaviour along only a few directions, because the pretrained representation already contains
most of what is needed. LoRA forces this: `ΔW = (α/r) B A` with `B` of shape `(d, r)` and `A` of shape `(r, k)` has rank at most `r`.
For 768 × 768 and `r = 8`: `8 · (768 + 768) = 12,288` parameters instead of `589,824` (2%). The table shows the restriction costs
nothing here: 0.824 against 0.819, well inside seed noise.

**2. The frozen base.** The pretrained weights are not trained, so they need **no gradients and no Adam state** (4 bytes instead of 16
per weight): 0.28 GB instead of 1.07 GB. The trained result is a **small adapter** (2.97 MB against 268 MB): one copy of the base can
serve many tasks by swapping adapters, and after training `B A` can be **merged** into `W`, so inference costs nothing extra. Because
`W` never changes, the model cannot drift far from what pretraining learned: less **catastrophic forgetting**, and a large learning
rate cannot destroy the base.

**3. The initialisation.** With `B = 0`, `ΔW = 0`: at step 0 the model is **exactly** the pretrained one, so training starts from the
good point instead of a randomly perturbed one. `A` must be random because the gradient of `B` is `(scale ·) grad_out · (A x)ᵀ`, which
is non-zero only if `A ≠ 0`; once `B` moves, `A` gets gradients too. Both random: the model starts with a random perturbation of every
adapted layer (noise added to pretraining). Both zero: each gradient passes through the other zero matrix, so neither ever moves.

**4. Rank, targets, learning rate.** `r` sets how expressive the update can be (and its cost, linear in `r`); the targets set where the
model may change (query/value only, or every linear layer). On this easy task accuracy hardly depends on either: r = 1 to 32 and
"all linear" are all within two points, inside seed noise, so the cheap configuration is enough; harder tasks (or a larger distance
from the pretraining domain) may need a higher rank or more targets, chosen on the validation set with several seeds. The learning
rate must be larger because the new matrices start from zero and must travel far, while the frozen base cannot be harmed by large
steps: `1e-4` left the adapter almost untrained (loss still `ln 2`).

**Checklist: your answer should mention**
- [ ] ★ the update `ΔW = (α/r) B A` has **rank ≤ r**; parameter count `r(d + k)` vs `d·k` (12,288 vs 589,824)
- [ ] ★ frozen base: **no gradient/optimiser state**, small adapter files, many tasks on one base, **merge** for free inference, less forgetting
- [ ] **B = 0** makes the start identical to the pretrained model; A random so B gets a gradient; both zero never trains
- [ ] rank/targets barely matter on an easy task (within seed noise); choose on validation; LoRA needs a **higher learning rate**

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
