## Walk-through

| part | computation | count |
|---|---|---|
| embeddings | 640 + 512 + 64 + 64 | 1280 |
| one layer | 4·1056 + 64 + (2048 + 64) + (2048 + 32) + 64 | 8544 |
| pooler | 32·32 + 32 | 1056 |
| classifier | 32·2 + 2 | 66 |
| total | 1280 + 2·8544 + 1056 + 66 | 19490 |
| LoRA r = 4, query + value, 2 layers | 2·2·4·(32 + 32) | 1024 |
| LoRA + classifier (what `peft` trains for `SEQ_CLS`) | 1024 + 66 | 1090 |
| LoRA share | 100 · 1024 / 19490 = 5.254 | 5.25% |

## The lesson

In this toy model the layers dominate because the vocabulary is tiny; in BERT-mini the **embeddings** are 71% (30,522 · 256). The
head is always tiny. LoRA's cost grows with `r · (d_in + d_out)`, linearly in the width, while a full matrix grows with `d_in · d_out`:
at width 32 LoRA is 5% of the model, at width 256 with `r = 8` it is 0.3% (chapter 6.3), at 4096 far less.
