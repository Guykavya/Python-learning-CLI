## Walk-through

| b | doc 0 (2 words) | doc 1 (6 words) |
|---|---|---|
| 0 | norm 1.00, score 0.470 | norm 1.00, score 0.470 (tie, stable sort keeps doc 0 first) |
| 0.75 | norm 0.70, score 1.175/2.05 = 0.573 | norm 1.60, score 1.175/3.40 = 0.346 |

## The lesson

With `b = 0` length is ignored and the two documents tie. With the usual `b = 0.75` the shorter document wins: one mention among two words is a larger share of what the document is about than one mention among six. That is usually right for chunks; it can be wrong when a long chunk is long because it is detailed and on topic, which is one reason chunk sizes should be roughly even.
