## Model answer

**Backpropagation is the chain rule applied from the loss backwards, reusing the numbers of the forward pass.** The forward pass saves
every layer's input `A` and pre-activation `Z`. Going backwards, each layer receives one array `dZ` (the gradient of the loss with
respect to its output) and turns it, with two matrix products, into its own parameter gradients (`dW = Aᵀ dZ`, `db = Σ dZ`) and into
the `dZ` of the layer below (`(dZ Wᵀ) ⊙ φ'(Z)`).

The key is **reuse**: the gradient arriving at a layer summarises everything above it, so it is computed once and shared by all the
parameters below. No path through the network is walked twice. The backward pass does about the same matrix products as the forward
pass, so the full gradient costs a small constant times one forward pass (often quoted as 2–3 times), however many parameters there are.

The numerical gradient nudges one parameter at a time, up and down, and reruns the whole network each time: **2P forward passes** for
`P` parameters. For the chapter's 2,778 parameters that is 5,556 passes, which explains a ratio of hundreds; for 100 million parameters
it would be 200 million forward passes for a single training step. It is unusable for training.

We still keep it as a **gradient check**, because it needs no derivation and so is independent of the code it checks. A missing
transpose, a forgotten activation derivative or a wrong `1/N` still lets the loss fall slowly, and only a comparison with finite
differences catches it. It is trustworthy under conditions: float64 (float32 is too coarse), central differences with `eps` around
1e-6, a relative error (`< 1e-6` good, `> 1e-3` a bug), a tiny network and batch so it runs fast, and inputs kept away from ReLU's kink
at 0, where the numerical derivative straddles two slopes.

Backpropagation pays in **memory**: every activation of the forward pass is stored until the backward pass uses it. Large models trade
some of that back for compute by recomputing activations (gradient checkpointing).

**Checklist: your answer should mention**
- [ ] chain rule, applied from the output backwards
- [ ] ★ reuse of the forward values and of the arriving gradient: cost ≈ a small multiple of one forward pass, independent of `P`
- [ ] ★ the numerical gradient needs 2P forward passes (200 million for 100 million parameters)
- [ ] gradient check: the numerical gradient stays as an independent test of hand-written backward code (float64, central, small net, away from kinks)
- [ ] backpropagation's price is memory for the stored activations

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
