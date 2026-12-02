## Model answer

**1. Collapse at `3e-3`.** A loss of 0.696 is `ln 2`: the model outputs about 50/50 (or one class with a tiny margin) for every
review, and accuracy 0.500 on balanced data means it predicts **the same class for everything**. It did not explode (no `nan`);
it silently collapsed to a constant predictor. That is the typical form of "too high" in fine-tuning: quiet, not dramatic.

**2. Destroying pretraining.** The pretrained weights sit in a good region that took enormous compute to find; fine-tuning should
move them **a little**. AdamW's step size is roughly the learning rate for every parameter, whatever the gradient's size, so
`3e-3` changes every one of 11 million weights by about that much per step, which is large compared with typical weights of
size 0.02–0.05. After a few dozen steps the features that made the representation useful (attention patterns, word meanings) are
overwritten by noise driven by the random head's gradients: **catastrophic forgetting**. The model ends up worse than its starting
point and cannot find its way back, because the knowledge cannot be rebuilt from 1,000 reviews. From scratch there was nothing to
lose; here the large rate throws away the very thing you started from.

**3. Too small at `1e-5`.** The weights barely move in 3 epochs: the loss falls slowly (0.679 at the end) and accuracy (0.618) is
well below what the model can reach. It is under-trained, not broken. The curves differ: too small = a loss that **is still
falling slowly** (more epochs or a larger rate would help); too large = a loss that drops or jumps and then **sits flat at `ln 2`**,
with accuracy stuck at the majority share, and more training does not help.

**4. Warm-up and LoRA.** At step 0 the head is random, so its gradients, which flow back into the whole body, are large and
meaningless. Warm-up starts the rate at 0 and raises it over the first 5–10% of steps, so those early, noisy updates are tiny; by
the time the rate is full, the head has learned something sensible and the gradients point somewhere useful (clipping adds a cap on
rare large gradients). LoRA freezes the pretrained weights, so a large rate **cannot damage them**, and its new parameters start from
zero (`B = 0`) and must move far; a rate that is safe for pretrained weights is too timid for them, hence `1e-4` did nothing there.

**Checklist: your answer should mention**
- [ ] ★ `3e-3` **collapsed** to a constant prediction: loss ≈ `ln 2`, accuracy = class share (0.5)
- [ ] ★ too large a rate overwrites the pretrained features (**catastrophic forgetting**); the useful starting point is lost
- [ ] too small = **under-trained**, loss still falling; distinguish the two from the loss curve
- [ ] **warm-up** keeps early updates small while the random head's gradients are noisy; LoRA's frozen base tolerates (and its zero-init `B` needs) a larger rate

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
