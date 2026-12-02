## Hint 1

Why must you work on a copy? What would the caller's model look like after 200 steps of memorising one batch? And when exactly can you
stop early?

## Hint 2

`m = copy.deepcopy(model)`, `m.train()`, `opt = torch.optim.Adam(m.parameters(), lr=lr)`. Loop `steps` times over the same batch: zero,
forward, loss; if `loss.item() < threshold` return `True`; backward, step. After the loop return `False`.

## Hint 3

```text
m = deepcopy(model); m.train(); opt = Adam(m.parameters(), lr)
repeat steps times:
    opt.zero_grad(); loss = cross_entropy(m(xb), yb)
    if loss < threshold: return True
    loss.backward(); opt.step()
return False
```
