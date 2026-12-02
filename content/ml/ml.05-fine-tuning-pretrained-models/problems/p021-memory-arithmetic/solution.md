## Walk-through

| line | computation | value |
|---|---|---|
| full | 16 · 67e6 / 1e9 | 1.072 → 1.07 |
| lora | (268e6 + 7.2e6) / 1e9 | 0.2752 → 0.28 |
| saved | 1.072 − 0.2752 | 0.7968 → 0.80 |
| ratio | 1.072 / 0.2752 | 3.895 → 3.9 |
| 7B full | 16 · 7e9 / 1e9 | 112.00 |
| 7B lora | (28e9 + 12 · 35e6) / 1e9 | 28.42 |

## The lesson

With LoRA, memory is dominated by the frozen weights (4 bytes each); the optimiser's share almost disappears. For a 7B model that is
the difference between 112 GB (several GPUs) and 28 GB (one large GPU, or 4-bit weights with QLoRA). The forward and backward passes
still run through the whole model, so speed improves much less than memory.
