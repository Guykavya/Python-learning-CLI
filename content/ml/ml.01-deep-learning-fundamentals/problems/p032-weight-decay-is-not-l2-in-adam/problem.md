# Weight decay is not L2 in Adam

Chapter sections 5.2 and 10.2. For plain SGD, adding `(λ/2)‖w‖²` to the loss and "decaying" the weights by `lr · λ · w` each step
are the same thing. For Adam they are not: an L2 term in the loss puts `λw` into the gradient, and Adam then divides the whole
gradient by `sqrt(v̂)`. Weights with large gradients are hardly decayed at all. AdamW subtracts `lr · λ · w` **outside** the
rescaling, so every weight shrinks by the same share.

Write two functions (NumPy only):

1. `adam_first_step(w, g, lr, wd_decoupled=0.0, betas=(0.9, 0.999), eps=1e-8)`: one Adam step **from zero state** (`m = v = 0`,
   step number `t = 1`), with bias correction, then the decoupled decay. Return a **new** array:

   ```text
   m = (1 − β1)·g      v = (1 − β2)·g²      m̂ = m/(1 − β1)      v̂ = v/(1 − β2)
   w_new = w − lr · m̂ / (sqrt(v̂) + eps) − lr · wd_decoupled · w
   ```

   L2 in the loss is not a parameter: the caller passes `g + λ·w` as the gradient.

2. `adam_run(w0, grad_fn, lr, steps, l2=0.0, wd=0.0, betas=(0.9, 0.999), eps=1e-8)`: `steps` Adam steps from `w0` (work on a copy).
   At step `t = 1, 2, ...`: `g = grad_fn(w) + l2 · w`; update `m`, `v`; bias-correct with `1 − β1^t` and `1 − β2^t`; then
   `w = w − lr · m̂/(sqrt(v̂) + eps) − lr · wd · w`. Return the final `w`.

## Example

```text
w = [2.0, -1.0, 0.5],  g = [10.0, 0.01, 1.0],  lr = 0.01,  λ = 0.1

adam_first_step(w, g + 0.1 * w, 0.01)                 -> [1.99, -0.99, 0.49]       (L2: every weight moves by lr)
adam_first_step(w, g, 0.01, wd_decoupled=0.1)          -> [1.988, -1.009, 0.4895]   (AdamW: extra lr·λ·w)
```

At the first step `m̂ / sqrt(v̂) = g / |g|`, the sign of `g`: Adam's first step moves every weight by about `lr`, whatever the size of
its gradient. That is why the L2 term vanishes into the sign of `g + λw`. The tests compare `adam_run` with a slow step-by-step
version to `1e-12`.
