# Unnormalised inputs

Chapter sections 10.1–10.3 (bug 7) and 4.1. In the chapter, multiplying the digit inputs by 50 changed the first-batch statistics from
mean ≈ 0, std ≈ 0.86 to mean ≈ -2, std ≈ 44; the initial loss rose from 2.31 to 3.98 (ln 10 = 2.30); and the SGD run (momentum 0.9,
lr 0.05) ended at chance accuracy, 0.10. Yet the same network could still memorise one batch with Adam.

Explain in `answer.md` (about 150–250 words):

1. why ×50 inputs give a **large initial loss** and **unstable steps** (think about the size of the first layer's pre-activations, the
   logits, and the gradient of the first layer's weights);
2. why Adam can still overfit one batch while SGD with a fixed learning rate fails;
3. what normalising does and **which statistics** to use: why the mean and standard deviation must come from the **training** set only,
   and must then be applied unchanged to validation, test and production inputs.

## Example

A good answer to point 1 might start: "The first layer computes `x @ W + b`; with inputs 50 times larger, every pre-activation is about
50 times larger, so ..."

## After you answer

Compare with the model answer and tick the checklist.
