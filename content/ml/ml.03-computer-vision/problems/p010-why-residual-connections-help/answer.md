## Model answer

**1. The identity path in the gradient.** For one block, `∂y/∂x = I + ∂F/∂x`. Through `L` blocks the chain rule multiplies `L` such
factors: `∂y_L/∂x_0 = Π (I + J_l)` with `J_l = ∂F_l/∂x`. Expanding the product gives `I + Σ J_l + (products of two J's) + ...`: there is
always a term `I`, a direct path that carries the gradient from the loss to layer 1 **unchanged**, whatever the `J_l` are. In a plain
stack the gradient is `Π J_l` only. If each `J_l` shrinks vectors (small weights, saturated `tanh`: derivative below 1), the product
shrinks **exponentially** with depth. That is the plain column: 8e-3 at depth 5, 1e-8 at 30, 1e-15 at 60, so the first layer of a deep
plain network effectively does not learn. The residual column stays around 1 to 10 because the identity term is always there.

**2. Why the residual gradient grows.** Each factor `I + J_l` can be slightly larger than 1 in some directions, and their product grows
with depth; here the activations also grow, because each block **adds** `tanh(...)` to `x` with nothing to rescale it. Growth is the
milder problem (it can be tamed by a smaller learning rate or clipping), but it is not free. Real ResNets have **batch normalisation**
inside `F` (and often a zero-initialised last batch-norm scale), which keeps each block's contribution small at the start, so the
network starts close to the identity and the signal neither explodes nor vanishes.

**3. Degradation is an optimisation problem, not overfitting.** Overfitting means low training error and high validation error. The
deeper plain network has a **higher training error**: the optimiser fails to find weights that are at least as good as the shallower
network's, even though such weights exist (copy the 20 layers, make the other 36 the identity). For a plain stack, "be the identity" means
learning very specific weights through non-linearities, with vanishing gradients on the way. For a residual block it means `F(x) = 0`:
weights near zero, which is where training starts. So extra blocks cost little, and depth helps when it can.

**4. Projection shortcuts.** A `1x1` convolution (plus batch norm) on the shortcut is a learned linear map, not the identity, so the
gradient through it is multiplied by that map's weights: the clean `I` term is replaced by `W_proj`. A few of these are harmless; if every
block had one, we would be back towards a plain stack. That is why ResNets change shape only at a handful of stage boundaries (here once,
in `ResBlock(16, 32, stride=2)`) and keep the identity shortcut everywhere else.

**5. Not fixed by residual connections.** They make **depth trainable**; they do not add data, fix labels or prevent overfitting. In
section 4.5, on 8x8 digits, a plain `SmallCNN` with 5,178 parameters is about as accurate as `TinyResNet` with 19,706: the task does not
need depth, so the residual network buys nothing. Other examples: wrong normalisation, augmentation that changes the label, too little data.

**Checklist: your answer should mention**
- [ ] ★ `∂y/∂x = I + ∂F/∂x`: the **identity path** gives the gradient a direct route through every block
- [ ] ★ plain stacks multiply `L` Jacobians, so the **gradient** shrinks exponentially with **depth** (the 1e-8 at depth 30)
- [ ] the residual gradient does not vanish; it can grow in the toy because there is no normalisation (batch norm in real ResNets)
- [ ] **degradation**: deeper plain nets have higher *training* error, an optimisation failure, not overfitting
- [ ] "do nothing" = `F(x) = 0` is easy for a residual block, hard for a plain stack
- [ ] projection shortcuts replace `I` by a learned map, so they are used only where the shape changes
- [ ] residual connections do not fix data problems or overfitting (TinyResNet ≈ SmallCNN on 8x8 digits)

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
