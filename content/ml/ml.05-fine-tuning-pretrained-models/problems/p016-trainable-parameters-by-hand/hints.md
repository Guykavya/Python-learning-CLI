## Hint 1

Embeddings: `20·32 + 16·32 + 2·32 + (32 + 32)`. One layer: four `Linear(32, 32)`, `Linear(32, 64)`, `Linear(64, 32)` and two
LayerNorms. `count("")` matches every name.

## Hint 2

`4 · 1056 = 4224`; `Linear(32, 64)` has `32·64 + 64`; `Linear(64, 32)` has `64·32 + 32`; two LayerNorms `2 · 64`.

## Hint 3

```text
total = embeddings + 2 * layer + pooler + classifier = 1280 + 2·8544 + 1056 + 66
lora = 2 (query, value) * 2 layers * 4 * (32 + 32); share = 100 * lora / total, two decimals
```
