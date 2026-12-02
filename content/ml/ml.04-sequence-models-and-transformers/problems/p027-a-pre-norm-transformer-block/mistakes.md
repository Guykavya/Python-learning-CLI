- **Post-norm** (`x = ln1(x + attn(x))`): the output differs from the pre-norm formula and the test that recomputes it fails.
- **Adding the normalised input back** (`h = ln1(x); x = h + attn(h)`): the residual stream is normalised at every block; the test
  that zeroes both sub-layers expects the block to return `x` unchanged.
- **Counting the head**: with weight tying the output layer is the token embedding, so `V·C` must not be counted twice.
- **Forgetting the final layer norm** (`ln_f`) or the biases (`3C` for `qkv`, `C` for `proj`, `4C` and `C` in the MLP).
