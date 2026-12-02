## Hint 1

How many batches per epoch for 64 examples in batches of 32? `int(0.25 * 10)` rounds which way?

## Hint 2

During the warm-up the factor is `step / warmup`; after it, `(total - step) / (total - warmup)`, here `(10 - step) / 8`.

## Hint 3

```text
step 0: 0/2, step 1: 1/2, step 2: 8/8, step 3: 7/8, ..., step 9: 1/8   (times 1e-3, six decimals)
```
