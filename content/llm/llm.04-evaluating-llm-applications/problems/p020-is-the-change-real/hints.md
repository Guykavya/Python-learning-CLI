## Hint 1

For each row: `n` is the number of questions that changed, `k` the smaller count. The tail probability adds the binomial coefficients up to `k` and divides by `2^n`; double it.

## Hint 2

A: n = 9, k = 1: (1 + 9) / 512 = 0.01953, doubled 0.0391. B: n = 8, k = 3: (1 + 8 + 28 + 56) / 256 = 0.3633, doubled 0.7266. C: n = 16, k = 4: (1 + 16 + 120 + 560 + 1820) / 65536 = 0.0384, doubled 0.0768.
