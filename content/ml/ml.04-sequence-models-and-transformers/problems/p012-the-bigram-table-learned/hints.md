## Hint 1

What are the inputs and targets when the model only looks at the current token? You do not need `get_batch` here: every pair
`(data[i], data[i + 1])` is one example, and all of them fit in one batch.

## Hint 2

`nn.Embedding` already returns the logits row; `F.cross_entropy(logits (N, V), targets (N,))` takes logits, not probabilities. The usual
three lines per step: `zero_grad`, `backward`, `step`. Why can this model never get below the counted loss, however long it trains?

## Hint 3

```text
torch.manual_seed(seed); model = BigramLM(V); opt = Adam(model.parameters(), lr)
x, y = data[:-1], data[1:]
repeat steps: loss = cross_entropy(model(x), y); opt.zero_grad(); loss.backward(); opt.step()
return model
```
