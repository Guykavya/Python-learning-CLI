# Why zeros do not shrink the file

Chapter sections 4.1 to 4.4. A colleague prunes 90% of the weights of a model by magnitude (problem 10) and reports: "The model is 90%
smaller and about 10 times faster." You measure on the real model. The accuracy is within one point, but:

| model | weights equal to zero | saved file (KB) | latency at batch 64 (ms) |
|---|---:|---:|---:|
| original | 0% | 4,403 | 3.9 |
| unstructured pruning, 90% | 90% | 4,403 | 3.9 |
| structured: first hidden layer cut from 1,024 to 128 units | 0% (no zeros) | 590 | 0.8 |

Answer in `answer.md`:

1. Why did the file stay exactly as large after unstructured pruning? Why did the latency not change?
2. What would you have to change (in the storage and in the runtime) for the zeros to pay off?
3. Why did the structured version get smaller **and** faster without any special support?
4. If someone must reduce the model size and cannot change the runtime, which options from the chapter would you try first, in what order?

## Example

A good start for part 1: "A weight file stores a dense array: one number for every position, a zero included. The pruned model has the
same shape as the original, so ..."

## After you answer

Compare with the model answer and tick the checklist.
