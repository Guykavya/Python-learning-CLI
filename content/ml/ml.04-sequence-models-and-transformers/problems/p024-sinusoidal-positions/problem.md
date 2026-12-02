# Sinusoidal positions

Chapter sections 6.6 and 6.7. Self-attention has no sense of order, so each position gets an extra vector added to the token embedding.
The original transformer uses fixed waves:

```
PE[t, 2i]     = sin(t / 10000^(2i / C))
PE[t, 2i + 1] = cos(t / 10000^(2i / C))
```

Each pair of columns is a wave of a different wavelength: column pair 0 turns fastest (`sin t`, `cos t`), the last pair slowest.

Write `sinusoidal(T, C)` in `solution.py`: a `(T, C)` `torch.float32` tensor for positions `0 … T-1`, `C` even. Sine on the **even**
columns, cosine on the **odd** columns.

Two properties the tests check: the values at known positions (for example `PE[1, 0] = sin 1`, `PE[1, 1] = cos 1`), and that the dot
product of two positions depends only on their **offset**: `PE[t] · PE[t + k]` is the same for every `t` (it equals
`Σ_i cos(k / 10000^(2i/C))`, because `sin a sin b + cos a cos b = cos(a - b)`).

Use only torch (no scikit-learn, SciPy or pandas: with torch loaded they do not fit in the runner's memory cap).

## Example

```python
pe = sinusoidal(64, 32)
pe.shape                       # torch.Size([64, 32])
pe[0, :6]                      # tensor([0., 1., 0., 1., 0., 1.])
pe[1, :4]                      # tensor([0.8415, 0.5403, 0.5332, 0.8460])
float(pe[0] @ pe[1]), float(pe[10] @ pe[11])     # both about 15.314
```
