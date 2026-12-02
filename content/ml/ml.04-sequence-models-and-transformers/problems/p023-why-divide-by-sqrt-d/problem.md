# Why divide by √d

Chapter section 6.4. The chapter drew `q` and `k` with independent standard-normal entries and measured, for 1,000 softmax rows over 16
keys, the spread of the scores, the mean of the largest weight per row and the mean entropy of a row (the maximum, a uniform row over 16
keys, is `ln 16 = 2.773`):

| d | scores | std of scores | mean max weight | mean entropy |
|---|---|---|---|---|
| 4 | unscaled | 1.98 | 0.422 | 1.774 |
| 4 | scaled | 0.99 | 0.232 | 2.387 |
| 64 | unscaled | 7.95 | 0.852 | 0.393 |
| 64 | scaled | 0.99 | 0.251 | 2.354 |
| 1024 | unscaled | 32.30 | 0.965 | 0.086 |
| 1024 | scaled | 1.01 | 0.252 | 2.345 |

Answer in `answer.md`, in your own words, with formulas where they help:

1. If the entries of `q` and `k` are independent with mean 0 and variance 1, what are the mean and variance of `q · k = Σ q_i k_i` for
   vectors of length `d`? Check the "std of scores" column against your formula.
2. What does a softmax do to a row of scores whose spread is large (std 32)? Use the "mean max weight" and "entropy" columns.
3. Why is a saturated softmax bad for **learning**? (Think of the derivative of a softmax output with respect to its inputs when one
   weight is near 1.)
4. Why `√d` and not `d`? What would dividing by `d` do at `d = 1024`?
5. A colleague removes the scaling because "the network can learn smaller weights `W_q`, `W_k` by itself". What is wrong with relying on
   that, at initialisation?

## Example

A good answer to part 1 might start: "Each term `q_i k_i` has mean 0 and variance `E[q_i²] E[k_i²] = 1`, and the terms are
independent, so ..."

## After you answer

Compare with the model answer and tick the checklist.
