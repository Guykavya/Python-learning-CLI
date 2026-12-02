# Inverted dropout

Chapter section 10.4. During training, dropout switches off each value with probability `p`. **Inverted** dropout scales the
survivors by `1/(1 − p)` at training time, so the expected value stays the same and evaluation needs no change at all.

Write a class `Dropout(p=0.5, seed=0)` (NumPy only):

- `__init__`: `p` must satisfy `0 ≤ p < 1`, otherwise raise `ValueError`. Make one generator, `np.random.default_rng(seed)`, and keep it.
- `forward(x, train=True)`:
  - training with `p > 0`: draw a new mask with the generator, `keep = rng.random(x.shape) >= p`, store
    `mask = keep / (1 − p)` on the object and return `x * mask` (a new array; do not change `x`);
  - evaluation (`train=False`) or `p == 0`: return `x` unchanged and remember that there is no mask.
- `backward(dout)`: the gradient with respect to `x`, which is `dout * mask` with the mask of the **last** forward call, or `dout`
  unchanged when the last forward used no mask.

## Example

```text
d = Dropout(0.5, seed=1)
out = d.forward(np.full((400, 1000), 3.0))
(out == 0).mean()     -> about 0.5
out.mean()            -> about 3.0         (survivors are 6.0)
d.forward(x, train=False) is x  -> True    (evaluation: unchanged)
```
