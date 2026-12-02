## Hint 1

`model.named_parameters()` gives `("bert.embeddings.word_embeddings.weight", tensor)` pairs. Which names contain `"pooler"` or
`"classifier"`?

## Hint 2

An optimiser that receives frozen parameters does not update them through the gradient (they have none), but it still holds them, and
AdamW's weight decay is applied separately. Give it only what should train.

## Hint 3

```text
freeze_body: for n, p in model.named_parameters(): p.requires_grad = _is_head(n)
n_trainable: sum(p.numel() for p in model.parameters() if p.requires_grad)
make_optimizer: named = [(n, p) for n, p in named_parameters() if p.requires_grad]; two groups by p.ndim
```
