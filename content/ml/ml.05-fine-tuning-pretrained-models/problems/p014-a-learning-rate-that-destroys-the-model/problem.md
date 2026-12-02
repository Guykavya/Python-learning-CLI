# A learning rate that destroys the model

Chapter sections 4.1, 5.1 and common trap 6. The chapter fine-tuned BERT-mini on 1,000 reviews for 3 epochs with the loop of 4.2 and
five learning rates (measured in an earlier run):

| learning rate | validation accuracy | final training loss |
|---|---|---|
| `1e-5` | 0.618 | 0.679 |
| `5e-5` | 0.680 | |
| `1e-4` | 0.709 | |
| `1e-3` | 0.716 | |
| `3e-3` | 0.500 | 0.696 |

For comparison, LoRA (section 6.3) on the same data trained well at `3e-3` and **not at all** at `1e-4` (loss 0.692, accuracy 0.544).

Answer in `answer.md`:

1. What happened at `3e-3`? Explain the numbers 0.500 and 0.696 (hint: `ln 2 = 0.693`).
2. Why can too large a rate *destroy* what pretraining learned, and why is that worse than training from scratch with the same rate?
3. What happened at `1e-5`, and how would you tell it apart from the `3e-3` failure by looking at the loss curve?
4. How does the warm-up (4.1) protect the pretrained weights at the start, and why does LoRA want a rate thirty times larger?

## Example

A good answer to part 1 might start: "A two-class model that predicts the same class for every review has accuracy 0.5 on balanced
data and a cross-entropy of about ln 2, because ..."

## After you answer

Compare with the model answer and tick the checklist.
