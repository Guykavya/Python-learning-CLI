## Walk-through

Mass before each token: `0, 0.5, 0.7, 0.85, 0.95`.

| filter | kept | total | renormalised |
|---|---|---|---|
| top_p 0.8 | 0, 1, 2 (0.85 > 0.8 drops 3 and 4) | 0.85 | 0.5882, 0.2353, 0.1765 |
| top_p 0.9 | 0, 1, 2, 3 (0.95 > 0.9 drops 4) | 0.95 | 0.5263, 0.2105, 0.1579, 0.1053 |
| top_p 0.3 | 0 (0.5 > 0.3 drops 1) | 0.5 | 1.0000 |
| top_k 2 | 0, 1 | 0.7 | 0.7143, 0.2857 |

## The lesson

"Smallest set whose mass **reaches** p" means the token that crosses the threshold is kept: with only tokens 0 and 1 the mass would be
0.7, short of 0.8. Testing the mass *before* each token implements that, and it also guarantees the first token is always kept, so the
filter can never remove everything. Top-k cuts at a fixed count whatever the shape of the distribution; top-p adapts to it.
