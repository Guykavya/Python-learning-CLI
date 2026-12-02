## Walk-through

| step | row 0 (query [1, 1]) | row 1 (query [2, 0]) |
|---|---|---|
| scores `q·k` | 1, 3 | 2, 2 |
| scaled by `1/√2` | 0.707, 2.121 | 1.414, 1.414 |
| softmax | `1/(1 + e^1.41421)` = 0.196, 0.804 | 0.5, 0.5 (equal scores) |
| output `w @ v` | 10·0.196, 10·0.804 = 1.956, 8.044 | 5, 5 |
| causal weights | 1, 0 (key 1 is in the future) | 0.5, 0.5 |

## The lesson

Every number of attention is checkable with a pencil: dot products, a scale, a softmax per row, a weighted average. Row 1 shows that
equal scores mean an even split; row 0 that a score difference of only 1.4 already gives 80% of the weight to one key. The output is a
**convex combination** of the value vectors, so it always lies between them. The causal mask only changes which keys a row may see; a
row that sees one key gives it weight 1.
