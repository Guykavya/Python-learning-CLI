# Batch size and noise

Chapter sections 5.1 and 5.6. The chapter trained a logistic regression on digits (5–9 against 0–4) for 15 epochs with three batch
sizes. These are its measured training losses:

| run | epoch 1 | epoch 5 | epoch 15 |
|---|---|---|---|
| batch 1, lr 0.05 | 0.3246 | 0.2653 | 0.2517 |
| batch 32, lr 0.5 | 0.4665 | 0.3000 | 0.2826 |
| batch 1797 (all), lr 1.0 | 0.6642 | 0.5785 | 0.7265 |

Write an explanation (about 200–300 words) in `answer.md`. Cover:

1. why the gradient of a **small batch is noisy**, and how the size of that noise changes with the batch size `B`;
2. why the small batches still got further **per epoch** in the table above;
3. what the noise can **buy** you, besides cheap steps;
4. why the **learning rate** usually has to change when you change the batch size, and in which direction;
5. why people still use batches of 32–256 rather than 1.

## Example

A good opening sentence: "A mini-batch gradient is an average over `B` random examples, so it is an estimate of the full gradient."

## After you answer

Compare with the model answer and tick the checklist.
