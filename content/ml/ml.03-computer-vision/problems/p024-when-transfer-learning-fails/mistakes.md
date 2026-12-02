- Blaming "not enough epochs" or "the wrong architecture" first. The facts point at the recipe and the domain.
- Saying `requires_grad=False` freezes batch norm. It freezes the scale and shift, not the running mean and variance.
- Recommending the target set's own normalisation "because it is more accurate". The network's first layer was trained on the
  source's statistics.
- Concluding that transfer learning "does not work for medical images". It often does, with the right source and recipe; here it must be
  tested.
- Treating 0.60 vs 0.55 on 32 images as a result.
