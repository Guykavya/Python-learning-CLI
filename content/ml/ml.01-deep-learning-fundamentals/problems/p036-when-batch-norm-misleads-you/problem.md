# When batch norm misleads you

Chapter sections 11.1, 11.3 and 11.4. In the chapter batch norm rescued a 9-layer tanh network that did not learn at all (validation
accuracy 0.10 without it, 0.87 to 0.96 with it). But it also brings the single biggest source of bugs in small training code.

A colleague reports three things about their network with batch norm:

- (a) "Validation accuracy is 0.95 when I evaluate in batches of 256, but in production, where requests come **one at a time**, the
  predictions are nonsense."
- (b) "I had to cut the batch size to 4 to fit a larger model in memory, and now training is much noisier and the final accuracy
  is worse."
- (c) "We are moving to a transformer for text, and the guide says to use layer normalisation instead. Why?"

Write an explanation (about 200-300 words) in `answer.md`. Cover:

1. what batch norm computes in **training** mode and what it uses in **evaluation** mode, and the most likely cause of (a), with
   the one-line fix;
2. why (b) happens: what batch statistics from 4 examples do to the normalisation and to the running averages;
3. what **layer normalisation** normalises over, and why that removes both problems (c);
4. one more situation where the running statistics mislead (think of the data the model sees after deployment).

## After you answer

Compare with the model answer and tick the checklist.
