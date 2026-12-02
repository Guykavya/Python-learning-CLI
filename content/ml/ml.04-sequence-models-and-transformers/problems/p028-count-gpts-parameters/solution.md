## Walk-through

| line | computation |
|---|---|
| token embedding | 50 · 32 = 1600 |
| position embedding | 16 · 32 = 512 |
| attention, one block | qkv 32·96 + 96 = 3168, proj 32·32 + 32 = 1056: 4224 |
| mlp, one block | 32·128 + 128 = 4224, 128·32 + 32 = 4128: 8352 |
| layer norms, one block | 2 · (32 + 32) = 128 |
| final layer norm | 64 |
| head | the tied tensor, 50 · 32 = 1600 (no bias) |
| total | 1600 + 512 + 2 · (4224 + 8352 + 128) + 64 = 27584 |
| estimate | 12 · 32² · 2 = 24576 |

## The lesson

The head *reports* 1,600 parameters, but they are the token embedding's: the total counts that tensor once, so it is not
`27584 + 1600`. The `12 C² L` rule covers only the big matrices of the blocks; the rest (embeddings, biases, norms) is 3,008 here.
For a small model the embeddings are a large share; for GPT-2 small (`C = 768`, 12 layers, 50,257 tokens) the blocks hold 85 million
and the token table another 38.6 million.
