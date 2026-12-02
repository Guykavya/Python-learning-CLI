# When transfer learning fails

Chapter sections 8.5, 8.6 and 8.8. A team fine-tunes an ImageNet-pretrained ResNet-18 to classify **grayscale microscopy images of
cells** into 4 classes, with **40 labelled images per class**. They report:

| what they tried | validation accuracy |
|---|---|
| train from scratch | 0.60 |
| frozen extractor, new head (batch size 4) | 0.55 |
| fine-tune everything, learning rate 1e-2 for all layers | 0.40 |

Other facts: they normalised the images with the mean and standard deviation of their own microscopy set; they copied the one grey
channel three times to make RGB; the validation set has 32 images.

Answer in `answer.md`:

1. Give **four** distinct reasons, each tied to a fact above, why the pretrained network does not help here. For each, cite the part of
   the chapter that shows or explains the effect (the domain-C row of the table in 8.5, the batch-norm trap in 8.3, ...).
2. For each reason, what would you change or try first?
3. How confident can they be that 0.60 beats 0.55? What would you ask them to report?
4. In which situation would you expect the frozen extractor to be the **best** of the three options?

## Example

The chapter's own experiment (section 8.5, mean of 3 subsets) for its "very different" target, transposed noisy digits:

| images/class | scratch | frozen, BN fixed | fine-tune |
|---|---|---|---|
| 2 | 0.460 | 0.359 | 0.432 |
| 10 | 0.733 | 0.543 | 0.722 |

## After you answer

Compare with the model answer and tick the checklist.
