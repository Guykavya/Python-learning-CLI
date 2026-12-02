## Approach

The symptom (a loss far below the best possible on random data) says the model reads its targets. The only component that controls
what a position sees is the attention mask. `torch.triu` keeps the **upper** triangle: query `i` may look at keys `j >= i`, i.e. itself
and the **future**, and not the past. The target at position `t` is token `t + 1`, which is in the input, so the model learns to copy
it. The fix is the lower triangle.

## Code

The one changed line, in `CausalSelfAttention.forward`:

```python
allowed = torch.tril(torch.ones(T, T, dtype=torch.bool))          # key j <= query i
```

## Complexity

Unchanged.

## Another way

Prefer a test over reading the mask: both conventions exist (`True` = allowed for `masked_fill(~mask)` and
`F.scaled_dot_product_attention`; `True` = forbidden for `nn.MultiheadAttention`), so a mask that "looks right" can be inverted. The
perturbation test and the gradient test of chapter 7.4 catch every kind of leak, including ones outside attention (a wrong target
shift, a bidirectional layer).
