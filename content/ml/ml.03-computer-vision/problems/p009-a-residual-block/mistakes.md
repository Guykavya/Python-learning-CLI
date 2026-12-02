- **No projection when only the channels change** (`stride=1`, `c_in != c_out`): the addition fails with "The size of tensor a (8)
  must match the size of tensor b (16)".
- **Stride on the second convolution of `F`** but not on the shortcut (or the other way round): the shapes differ by a factor of 2.
- **ReLU inside `F` at the end, or no ReLU after the addition.** The zero-weight test then does not give `relu(x)`.
- **`bias=True` on the convolutions.** The parameter count is off by `c_out` per conv; batch norm's shift already does a bias's job.
- **Choosing the shortcut in `forward` with `if x.shape != ...`.** The projection's weights would be created on the fly and never
  trained; create every layer in `__init__`.
