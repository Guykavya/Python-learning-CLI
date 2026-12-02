## Hint 1

Which parameters changed during LoRA training? `model.named_parameters()` with a `requires_grad` filter lists exactly those.

## Hint 2

`load_state_dict(..., strict=False)` returns two lists, `missing_keys` and `unexpected_keys`. Which of the two is normal here, and
which means the adapter belongs to another model?

## Hint 3

```text
save: torch.save({n: p.detach().clone() for n, p in model.named_parameters() if p.requires_grad}, path)
load: state = torch.load(path, weights_only=True); res = model.load_state_dict(state, strict=False)
      if res.unexpected_keys: raise ValueError(...); return model
```
