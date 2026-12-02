# Symptom to bug

Chapter sections 10.1, 10.2 and 10.4. A model "does not learn" for a handful of recurring reasons, and each leaves a recognisable
symptom. Debugging is the skill of going from the symptom to the **check** that confirms the cause, before changing anything.

For each of the six stories below, write in `answer.md`: (a) the most likely bug, (b) **why** it produces exactly this symptom, and
(c) the cheap check that confirms it (a line of code or a number to look at), and the fix.

1. **NaN.** After a few hundred steps the printed loss becomes `nan` and stays there. Lowering nothing else, the run with a 10× smaller
   learning rate is fine.
2. **Stuck at 2.30.** A 10-class classifier's training loss sits at 2.30 from the first epoch to the last; accuracy is about 10%.
   (The data loader shuffles; the labels look right.)
3. **Train ≫ validation.** Training accuracy reaches 1.00 within 10 epochs; validation accuracy peaks at 0.83 at epoch 4 and then falls
   while the validation loss rises.
4. **Oscillates per batch.** The per-batch loss jumps up and down in a regular pattern; the model predicts one class for a while, then
   another. The dataset file is sorted by label.
5. **Early layers frozen.** A 4-layer network trains, but slowly and to a mediocre accuracy; after one backward pass the first three
   layers' `.grad` are `None`.
6. **Slow and worse, no error.** The loss falls, but stays around 1.5 where similar models reach 0.01, and accuracy ends 3 points below
   them. The model's `forward` ends with `return torch.softmax(logits, dim=1)` and the loss is `nn.CrossEntropyLoss()`.

## Example

A good answer to story 2 might start: "A loss of 2.30 is ln 10, the loss of a model that gives every class probability 1/10, so the
outputs do not depend on the input at all. Check ..."

## After you answer

Compare with the model answer and tick the checklist. Then order the eight steps of section 10.4 from memory.
