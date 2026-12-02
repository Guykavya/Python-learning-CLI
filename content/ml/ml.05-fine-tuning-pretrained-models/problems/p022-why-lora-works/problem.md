# Why LoRA works

Chapter sections 6.1 to 6.6. Measured in the chapter (DistilBERT, 1,000 reviews, 2 epochs):

| method | trainable parameters | validation accuracy | weights + optimiser | on disk |
|---|---|---|---|---|
| full fine-tuning | 66,955,010 | 0.8189 | 1.07 GB | 268 MB |
| LoRA r = 8 on `q_lin`, `v_lin` | 739,586 (1.1%) | 0.8236 | 0.28 GB | 2.97 MB |

And on BERT-mini (earlier run, 1,000 reviews, `lr = 3e-3`): r = 1: 0.698, r = 4: 0.711, r = 8: 0.721, r = 32: 0.708, all linear layers
with r = 8: 0.705. LoRA with `lr = 1e-4` stayed at the loss `ln 2` (0.544 accuracy).

Answer in `answer.md`, in your own words:

1. What is the **low-rank hypothesis**, and how does `ΔW = (α/r) B A` express it? Count the parameters of the update for a 768 × 768
   matrix with `r = 8`, against the full matrix.
2. Why is the base model **frozen**, and what does that give you besides fewer trainable parameters (think memory, storage, serving
   many tasks, and forgetting)?
3. Why is `B` initialised to **zero** and `A` randomly? What would go wrong with both random, or both zero?
4. What do the rank and the choice of target modules control, and what do the BERT-mini numbers say about choosing them? Why does
   LoRA need a much larger learning rate than full fine-tuning?

## Example

A good answer to part 1 might start: "Fine-tuning changes each weight matrix by some ΔW. The hypothesis is that the useful change
lies in a few directions, so ..."

## After you answer

Compare with the model answer and tick the checklist.
