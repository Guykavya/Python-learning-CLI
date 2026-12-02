## Hint 1

Do one module at a time with `C = 32`: `Embedding(50, 32)`, `Embedding(16, 32)`, `Linear(32, 96)`, `Linear(32, 32)`, `Linear(32, 128)`,
`Linear(128, 32)`, `LayerNorm(32)`.

## Hint 2

The head is `Linear(32, 50, bias=False)`, but its weight is then **replaced** by the token embedding's tensor. How many numbers does it
hold, and how many does `m.parameters()` count for the whole model?

## Hint 3

```text
total = token + position + 2 * (attention + mlp + two layer norms) + final layer norm      (the head is the token table: not again)
```
