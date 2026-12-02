## Model answer

**1. A product of Jacobians.** `∂h_t/∂h_(t-1) = diag(1 - h_t²) · W_hh`. The gradient that reaches step 0 from a loss at step 79 is the
product of 79 such matrices. Each factor shrinks most vectors: `1 - h²` is at most 1 (and smaller wherever tanh saturates), and at
PyTorch's default initialisation the spectral radius of `W_hh` is well below 1. A product of many factors smaller than 1 decays
**exponentially** with the distance, so after 79 steps only about 1e-22 of the signal is left. If the largest singular value were well
above 1 the product could grow exponentially instead: **exploding** gradients, which is why gradient clipping is standard (problem 19).

**2. No signal, no learning.** Gradient descent changes a weight only in proportion to its gradient. A gradient of 1e-22 relative to the
recent steps is numerically nothing: whatever the loss says about the first token never reaches the weights that read it. The model
can only learn short-range dependencies, however long it trains. This is a property of the **optimisation**, not of what the
network could represent.

**3. The additive path.** `c_t = f_t ⊙ c_(t-1) + i_t ⊙ g_t`, `h_t = o_t ⊙ tanh(c_t)`. Along `c_(t-1) → c_t` the gradient is multiplied
by `f_t` only, element-wise: no weight matrix and no tanh derivative at every step. If `f ≈ 1` the cell is copied almost unchanged and
the gradient flows back nearly undamped, like the identity path of a residual connection (ml.03). The RNN has no such path: everything
goes through `W_hh` and tanh at every step.

**4. Forgetting at initialisation, and the bias.** At initialisation the gate pre-activations are near 0, so `f = σ(0) ≈ 0.5`: the cell
loses about half of its content at every step, and `0.5^79` is tiny too (1e-17 in the table). Adding 1 to the forget gate's bias gives
`f ≈ σ(1) ≈ 0.73`, which decays far more slowly (1e-7 here; bias 3 gives 1e-2 in the chapter). The cell starts out remembering, and
training can still lower `f` where forgetting helps. PyTorch stacks the gates `i, f, g, o`, so the forget gate is the **second quarter**,
`bias_ih_l0[H:2H]` (and `bias_hh_l0[H:2H]`, which is simply added).

**5. Limits.** This is a gradient at **initialisation**, one number per model: it shows whether a learning signal can arrive, not
whether training will use it. Training changes the weights and gates. In the chapter's memory task (section 5.3) the GRU solved
`L = 20` and the default LSTM stayed at chance in the same budget, while the LSTM with forget bias 1 learned it: the gates give the
*possibility* to remember, and initialisation decides how easy it is to find. A tuned plain RNN (spectral radius 1.0) even beat the
default gated cells in the chapter's table.

**Checklist: your answer should mention**
- [ ] the RNN's Jacobian `diag(1 - h²) W_hh`, multiplied once per step
- [ ] ★ a product of factors below 1 **vanishes exponentially**; above 1 it **explodes** (clipping)
- [ ] a vanished gradient means the long-range dependency **cannot be learned**
- [ ] ★ the LSTM's **additive** cell path `c_t = f ⊙ c_(t-1) + i ⊙ g`: the gradient is multiplied only by `f`
- [ ] default gates are about 0.5, so the default LSTM also forgets; **forget bias 1** keeps `f` near 0.73
- [ ] the forget gate is the second quarter `[H:2H]` of the bias (gate order **i, f, g, o**)
- [ ] gradients at initialisation are not results after training (the memory experiment)

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
