## Walk-through

| quantity | arithmetic | value |
|---|---|---|
| weights | `64 * 1024 + 1024 * 10 = 65,536 + 10,240` | `75,776` |
| biases | `1024 + 10` | `1,034` |
| parameters | `75,776 + 1,034` | `76,810` |
| float32 bytes | `76,810 * 4` | `307,240` |
| int8 bytes | `76,810 * 1` | `76,810` |
| MACs per example | the same two products, no biases | `75,776` |
| bytes per MAC, batch 1 | `307,240 / 75,776` | `4.05` |
| bytes per MAC, batch 64 | `307,240 / (64 * 75,776)` | `0.063` |

Every line printed is one row of this table (the first line prints the weights and the biases together).

## The lesson

Size comes from **parameters times bytes per number**, and you can know it before writing any code: about 300 KB in float32, about 75 KB
in int8. The work is the **MACs**, and biases do not add to it (an addition per output is negligible next to thousands of multiplications).

The last two lines are the memory argument of the chapter. At batch 1 every weight is read from memory (4 bytes) to be used in one
multiply-accumulate, so the processor mostly waits for memory. At batch 64 the same read serves 64 examples: 64 times less memory traffic
per MAC. This is why batching raises throughput, and why a smaller number format (fewer bytes to read) can help a **memory-bound** layer.
