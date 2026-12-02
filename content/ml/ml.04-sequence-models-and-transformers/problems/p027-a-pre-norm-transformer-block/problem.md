# A pre-norm transformer block

Chapter sections 7.1 to 7.3. A transformer is a stack of identical blocks. Each block has two sub-layers, each wrapped in a residual
connection, with a layer norm **before** the sub-layer ("pre-norm"):

```
x = x + Attention(LayerNorm1(x))      <- tokens exchange information
x = x + MLP(LayerNorm2(x))            <- each token is processed on its own; MLP = Linear(C, 4C) -> GELU -> Linear(4C, C)
```

`solution.py` already contains the chapter's `CausalSelfAttention(C, n_heads)` (multi-head, causal). Write:

1. `class Block(nn.Module)`, `Block(C, n_heads)`, with exactly these attribute names: `self.ln1`, `self.ln2` (`nn.LayerNorm(C)`),
   `self.attn` (`CausalSelfAttention(C, n_heads)`), `self.mlp` (`nn.Sequential(nn.Linear(C, 4 * C), nn.GELU(), nn.Linear(4 * C, C))`).
   `forward(x)` maps `(B, T, C)` to `(B, T, C)` with the two pre-norm residual steps above.
2. `param_breakdown(V, block_size, C, L)`: by **formula only** (no module), the parameter counts of the chapter's GPT with `L` blocks,
   as a dict with keys `"embeddings"` (token and position tables), `"attention"`, `"mlp"`, `"layer norms"` (two per block plus the final
   one) and `"total"`. The output layer is **tied** to the token embedding, so it adds nothing. Every `nn.Linear` here has a bias.

The test builds a GPT from your `Block` and compares your formula with the real counts.

Use only torch (no scikit-learn, SciPy or pandas: with torch loaded they do not fit in the runner's memory cap).

## Example

```python
torch.manual_seed(0)
blk = Block(32, 4)
blk(torch.randn(2, 10, 32)).shape          # torch.Size([2, 10, 32])
sum(p.numel() for p in blk.parameters())   # 12704 = 12*C^2 + 13*C for C = 32
param_breakdown(98, 64, 64, 2)
# {'embeddings': 10368, 'attention': 33280, 'mlp': 66176, 'layer norms': 640, 'total': 110464}   (the chapter's GPT, section 7.3)
```
