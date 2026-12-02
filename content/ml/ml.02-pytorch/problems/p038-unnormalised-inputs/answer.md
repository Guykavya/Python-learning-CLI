## Model answer

**1. Large initial loss, unstable steps.** PyTorch initialises `nn.Linear` so that inputs of scale ~1 give pre-activations of scale
~1. With inputs 50 times larger, the first layer's pre-activations are ~50 times larger, and so (through the ReLUs) are the logits.
Large logits make the softmax confident at random, so the cross-entropy of the true class is far above ln C = 2.30 (3.98 here; larger
scales give larger losses). The gradient of the first layer's weights is `xᵀ · δ`, proportional to the input, so it is also ~50 times
larger than the gradients of later layers. One learning rate cannot suit both: right for the late layers, it makes the first layer
overshoot; small enough for the first layer, the rest barely learns. Steps bounce around, ReLUs die, and SGD with momentum ends at chance.

**2. Why Adam still memorises one batch.** Adam divides each parameter's step by a running estimate of its gradient's size, so every
parameter moves by about `lr` per step whatever its gradient scale. The 50× imbalance between layers is largely cancelled. SGD has
no such per-parameter scaling. (Adam is not a fix: the bad conditioning still slows it and hurts generalisation.)

**3. Normalise with training statistics.** Standardise each feature: `x' = (x − μ) / σ`, giving mean ≈ 0 and std ≈ 1, the scale the
initialisation assumes, so all layers' gradients are comparable and one learning rate works. Compute `μ` and `σ` on the **training set
only**: using validation or test data leaks information about them into training, so the evaluation is optimistic. Store `μ` and `σ`
with the model and apply the **same** numbers to validation, test and production inputs (the deployable artefact of p039); recomputing
them on each new batch would shift the inputs the model sees. Add a small epsilon or a floor to `σ` for constant pixels.

**Checklist: your answer should mention**
- [ ] pre-activations and logits scale with the input: confident random predictions, so the initial loss is far above ln C
- [ ] ★ the first layer's weight gradient is proportional to the input: layers get gradients of very different sizes, one lr cannot fit
- [ ] Adam's per-parameter scaling explains why one batch can still be memorised (SGD has none)
- [ ] normalise to mean 0, std 1 per feature: the scale the initialisation assumes
- [ ] ★ statistics from the training set only (no leakage), saved and applied unchanged to validation, test and production

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
