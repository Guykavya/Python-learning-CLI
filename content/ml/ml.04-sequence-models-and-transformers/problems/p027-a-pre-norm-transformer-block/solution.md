## Approach

The block is two lines: normalise, transform, add back the **un-normalised** input. Keeping the residual stream un-normalised is what
makes deep pre-norm stacks train reliably: the identity path from the output back to the embeddings is never interrupted. The parameter
formula follows the modules one by one: about `12C²` per block (`4C²` attention, `8C²` MLP), plus the embeddings.

## Code

```python

class Block(nn.Module):
    """Pre-norm transformer block: x = x + attn(ln1(x)); x = x + mlp(ln2(x))."""
    def __init__(self, C, n_heads):
        super().__init__()
        self.ln1, self.ln2 = nn.LayerNorm(C), nn.LayerNorm(C)
        self.attn = CausalSelfAttention(C, n_heads)
        self.mlp = nn.Sequential(nn.Linear(C, 4 * C), nn.GELU(), nn.Linear(4 * C, C))

    def forward(self, x):
        x = x + self.attn(self.ln1(x))                                  # tokens exchange information
        return x + self.mlp(self.ln2(x))                                # each token is processed on its own


def param_breakdown(V, block_size, C, L):
    """Parameter counts of the chapter's GPT (tied head, biases everywhere except the head), by formula."""
    emb = V * C + block_size * C
    attn = L * (4 * C * C + 4 * C)                                      # qkv: 3C^2 + 3C, proj: C^2 + C
    mlp = L * (8 * C * C + 5 * C)                                       # C -> 4C: 4C^2 + 4C, 4C -> C: 4C^2 + C
    norms = (2 * L + 1) * 2 * C                                         # ln1, ln2 per block and ln_f; each has weight and bias
    return {"embeddings": emb, "attention": attn, "mlp": mlp, "layer norms": norms, "total": emb + attn + mlp + norms}
```

## Complexity

One block: O(B · T · C²) for the linear layers and O(B · T² · C) for attention. The formula is O(1).

## Another way

The original transformer is **post-norm**: `x = LayerNorm(x + Attention(x))`. It works for shallow stacks but needs a careful
learning-rate warm-up as depth grows, because every residual path passes through a normalisation. Some models (LLaMA) replace
`LayerNorm` by `RMSNorm` (no mean subtraction, no shift: `C` parameters instead of `2C`) and the MLP by a gated variant (SwiGLU, three
matrices instead of two).
