## Hint 1

Where does the layer norm go in a **pre**-norm block: on the input of the sub-layer, or on the sum? What gets added back to `x`, the
normalised `x` or the original?

## Hint 2

Count one sub-layer at a time. `nn.Linear(a, b)` has `a·b + b` parameters, `nn.LayerNorm(C)` has `2C` (a scale and a shift),
`nn.Embedding(n, C)` has `n·C`. The attention has a `Linear(C, 3C)` and a `Linear(C, C)`.

## Hint 3

```text
forward: x = x + attn(ln1(x)); return x + mlp(ln2(x))
attention per block = (3C·C + 3C) + (C·C + C) = 4C² + 4C
mlp per block       = (4C·C + 4C) + (4C·C + C) = 8C² + 5C
layer norms         = (2L + 1) · 2C;  embeddings = V·C + block_size·C
```
