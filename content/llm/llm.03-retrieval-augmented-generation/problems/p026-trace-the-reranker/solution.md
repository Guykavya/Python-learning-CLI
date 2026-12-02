## Walk-through

| candidate | passage terms (relevant ones) | coverage | bigrams | title | score |
|---|---|---|---|---|---|
| c1 | refund, take | 2/3 | (refund, take): 1/2 | refund: 1/3 | 0.67 + 0.30 + 0.13 = 1.10 |
| c2 | shipp, tak, 3, -5 … | 0 | 0 | 0 | 0.00 |
| c3 | refund, tak, long | 2/3 | 0 | 0 | 0.67 |
| c4 | long, refund, take, … | 3/3 | 2/2 | 1/3 | 1.00 + 0.60 + 0.13 = 1.73 |

The query has no numbers, so `numbers` is 0 everywhere (`3-5` in c2 becomes the tokens `3` and `-5`, which do not matter here).

## The lesson

Looking at the question and a passage **together** lets the reranker reward the exact phrase ("refund take") and the title, which neither BM25 nor a vector sees in this form. The crude stemmer cuts both ways: `takes` → `tak` cost c2 and c3 a match. A learned cross-encoder reranker does the same job with far better features.
