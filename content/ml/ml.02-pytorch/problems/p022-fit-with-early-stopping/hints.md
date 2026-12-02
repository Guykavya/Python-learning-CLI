## Hint 1

`model.state_dict()` returns a dict of tensors that **share memory** with the parameters. What happens to a "saved best" dict made
that way when training continues? How do you make a real copy?

## Hint 2

Track three variables: `best` (lowest validation loss so far), `best_state` (a copy: `{k: v.clone() for k, v in
model.state_dict().items()}`) and `bad` (epochs since the last improvement). On improvement reset `bad` to 0; otherwise add 1 and stop
when it reaches `patience`. After the loop, `model.load_state_dict(best_state)`.

## Hint 3

```text
opt = AdamW; loss_fn = CrossEntropyLoss
best, best_state, bad = inf, None, 0
for ep in range(epochs):
    tl = run_epoch(train, opt); vl, va = run_epoch(val)
    history.append({...})
    if patience is not None:
        if vl < best - 1e-6: best, bad = vl, 0; best_state = copy of state_dict
        else: bad += 1; if bad >= patience: break
if best_state: model.load_state_dict(best_state)
return history
```
