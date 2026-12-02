## Hint 1

What could make two calls of `predict_proba` on the same model give different answers? Which switch turns that off? Then: which
operation turns logits into probabilities, and on which dimension?

## Hint 2

Build a list of views, compute `F.softmax(model(v), dim=1)` for each, stack them and take the mean over the new dimension 0. The mean of
two probability rows still sums to 1; the softmax of the mean logits is a different (geometric) average.

## Hint 3

```text
model.eval()
with torch.no_grad():
    views = [X] + ([X.flip(3)] if tta else [])
    return torch.stack([softmax(model(v), dim=1) for v in views]).mean(0)
```
