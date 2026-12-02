- **Only the model.** AdamW restarts with zero moments: the next steps are much larger than in the uninterrupted run (the chapter
  measured a 0.15 weight difference).
- **Forgetting the scheduler.** The learning rate jumps back to its starting value.
- **Forgetting the data generator.** Epochs 4–6 see different batch orders.
- **Forgetting the global RNG.** Dropout masks differ, so even with the same batches the weights drift apart.
- **Saving `torch.__version__` or other custom objects** in the file: `weights_only=True` refuses them; store plain types only.
- **Returning `c["epoch"]` as a tensor**: `range(ep, 6)` then fails or behaves oddly.
