# Xavier and He initialisation

Chapter sections 9.2 and 9.5. A layer multiplies its input by a random matrix. If the entries are too small the signal shrinks
layer after layer; if too large it explodes. Xavier and He choose the spread so the signal keeps its size.

Write `init_weight(fan_in, fan_out, rule, rng)` that returns a `(fan_in, fan_out)` array drawn with `rng.normal(0, std, shape)`:

| `rule` | variance of each weight | std |
|---|---|---|
| `"he"` | `2 / fan_in` | `sqrt(2 / fan_in)` |
| `"xavier"` | `2 / (fan_in + fan_out)` | `sqrt(2 / (fan_in + fan_out))` |
| `"small"` | `0.0001` | `0.01` |

Any other `rule` raises `ValueError`. Use the generator `rng` you are given (do not make your own), so the same generator gives the
same matrix.

## Example

```text
W = init_weight(1000, 1000, "he", np.random.default_rng(1))
W.shape    -> (1000, 1000)
W.std()    -> about 0.0447   (sqrt(2/1000) = 0.04472)
```

The tests also push random inputs through 20 ReLU layers of width 256 built with your function: with He the root mean square of the
activations stays between 0.5 and 2 at every layer; with `"small"` it falls below 1e-10; with Xavier it decays to about 1e-3.
