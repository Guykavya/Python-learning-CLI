- Saying small batches give a **biased** gradient: a random mini-batch is unbiased; it is only noisy.
- Saying the noise falls like `1/B`: the standard deviation of an average falls like `1/√B`.
- Saying "bigger batch, same learning rate": with fewer, cleaner steps per epoch the rate is normally raised.
- Concluding from the table that batch 1 is "best": it is fastest per epoch here, but slow per second on real hardware, and the rates
  differ between the runs.
