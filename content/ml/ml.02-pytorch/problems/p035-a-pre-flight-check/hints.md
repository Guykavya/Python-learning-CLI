## Hint 1

Which check must come first so that the others cannot crash? What does `nn.functional.cross_entropy` do with a label equal to
`n_classes`? Which checks need the model at all, and which only look at `xb` and `yb`?

## Hint 2

Data-only checks: `yb.is_floating_point()`, `yb.min()`, `yb.max()`, `torch.unique(yb)`, `xb.mean()`, `xb.std()`. Model checks (only when
the labels are fine): `loss = F.cross_entropy(model(xb), yb)` in train mode, compare `loss.item()` with `math.log(n_classes)`, then
`loss.backward()` and look for `p.requires_grad and p.grad is None`. Finish with `model.zero_grad()`.

## Hint 3

```text
xb, yb = first batch
labels_ok = yb is integer and 0 <= min and max < C       -> else flag label_range
if len(yb) > 1 and one distinct label                    -> flag single_class
if |mean(xb)| > 5 or std(xb) > 5                         -> flag unnormalised
if labels_ok:
    model.train(); model.zero_grad(); loss = cross_entropy(model(xb), yb)
    if |loss - ln C| > 1: flag initial_loss
    loss.backward(); if any(requires_grad and grad is None): flag no_grad
    model.zero_grad()
return flags
```
