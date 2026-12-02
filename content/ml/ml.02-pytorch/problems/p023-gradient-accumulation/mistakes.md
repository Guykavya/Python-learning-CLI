- **No `/ k`.** The gradient is `k` times too large; with Adam the effect is hidden (Adam normalises), with SGD it is a `k`-times larger
  learning rate.
- **Not clearing first.** Stale gradients from a previous step are added in.
- **Clearing inside the loop.** Only the last micro-batch's gradient survives.
- **Stepping inside the loop.** That is just training with a small batch, not accumulation.
- **`total += loss`** without `.item()`: keeps every micro-batch's graph alive, which defeats the memory saving.
