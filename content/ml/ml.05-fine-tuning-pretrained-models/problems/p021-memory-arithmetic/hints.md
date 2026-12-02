## Hint 1

Full: `16 · 67e6` bytes. LoRA: `4 · 67e6 + 12 · 0.6e6` bytes. Divide by `1e9` for GB.

## Hint 2

`268e6 + 7.2e6 = 275.2e6` bytes is 0.2752 GB. Round to two decimals only when printing, and compute the difference and the ratio
from the unrounded values.

## Hint 3

```text
full 1.072 -> 1.07; lora 0.2752 -> 0.28; saved 0.7968 -> 0.80; ratio 1.072 / 0.2752 = 3.895 -> 3.9
7B: 16 * 7e9 = 112e9; 4 * 7e9 + 12 * 35e6 = 28.42e9
```
