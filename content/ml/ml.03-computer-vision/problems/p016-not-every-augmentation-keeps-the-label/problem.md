# Not every augmentation keeps the label

Chapter sections 6.1 and 6.3. The chapter trained the same small CNN on 150 digit images (15 per class) with different augmentations and
evaluated each on the same validation images, clean, shifted by up to one pixel, and with added noise (mean of 4 seeds):

| training augmentation | clean val | shifted val | noisy val |
|---|---|---|---|
| none | 0.898 | 0.561 | 0.690 |
| shift ±1 | 0.837 | 0.841 | 0.530 |
| shift ±1 + noise | 0.796 | 0.804 | 0.695 |
| hflip (wrong for digits!) | 0.841 | 0.522 | 0.570 |

Answer in `answer.md`:

1. Why does a horizontal flip **hurt** a digit classifier (give at least two different reasons), when the same flip is a routine,
   helpful augmentation for photos of cats?
2. For each task, say whether the transform is safe, unsafe or "it depends", and why: vertical flip for digits; any rotation for
   satellite images of fields; left-right flip for chest X-rays; colour jitter (hue changes) for a traffic-light classifier; small
   random crops for photos of birds.
3. Read the table: what did each augmentation buy, and what did it cost? Why is "which augmentation is best?" not answerable without
   saying **evaluated on what**?
4. Give a short procedure for choosing augmentations for a new task.

## Example

A good answer to part 1 might start: "A mirrored 2 is not a 2: for several digits the flip produces an image whose true label is
different or undefined, so ..."

## After you answer

Compare with the model answer and tick the checklist.
