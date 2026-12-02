## Model answer

**1 and 2. Four reasons, and what to do.**

- **The domain is far from the source** (sections 8.5, 8.6, 8.8). ImageNet features are tuned to natural photos: objects, textures,
  colours, typical scales. Grayscale cells under a microscope share little of that. The chapter's domain C (transposed digits) shows the
  pattern exactly: the frozen extractor was the **worst** option (0.36 to 0.54), because a fixed extractor tuned to the wrong features cannot
  be corrected by a new head; fine-tuning only caught up with scratch. *Try:* fine-tune everything with a small rate for the body; consider
  a network pretrained on microscopy or other medical images; or self-supervised pretraining on their own unlabelled images. Test, do not
  assume.
- **Learning rate too high on the pretrained layers** (sections 8.4 and 8.8). `1e-2` for every layer takes large steps on weights that
  were good; with 160 images the network quickly forgets the pretrained features and over-fits ("catastrophic forgetting"), which is why
  fine-tuning (0.40) is even worse than scratch. *Try:* discriminative learning rates, e.g. `1e-4` for the body and `1e-2` for the new head,
  or two stages: head only first, then everything with a small body rate (the chapter's project, section 9.3).
- **Batch norm with tiny batches** (sections 3.2 and 8.3). With batch size 4, freezing with `requires_grad=False` still lets every
  batch-norm layer update its running statistics from 4 images in train mode; the "frozen" extractor is quietly changed by noisy
  statistics, and the evaluation then uses them. *Try:* keep frozen batch-norm layers in eval mode (`bn_fixed`), or use a larger batch.
- **Wrong normalisation** (sections 1.2 and 8.8). A pretrained network expects inputs normalised with **its** statistics (ImageNet mean
  `[0.485, 0.456, 0.406]`, std `[0.229, 0.224, 0.225]`, on `[0, 1]` pixels). Their own statistics shift every input away from what the
  first layer was trained on. *Try:* use the pretrained statistics (repeating the grey channel three times is fine, as long as each copy is
  normalised with the matching channel's statistics).
- (Also acceptable: **too little data for 11 million parameters** when everything is fine-tuned; the input scale may differ from ImageNet's
  224x224 objects; leakage is unlikely here but should be ruled out.)

**3. Confidence.** With 32 validation images one image is about 3 points, so 0.60 against 0.55 is less than two images: noise. Ask for
results over several seeds and several splits (or cross-validation), with mean and spread, and the counts of correct images (section 9.5,
"judging on a tiny validation set" in the traps). Do not open the test set until a strategy is chosen.

**4. When frozen wins.** When the target looks like the source (the chapter's domain A: noisy versions of the same digits) and labels are
very scarce (2 to 5 per class): the pretrained features are already right, and a small head over fixed features cannot over-fit. In the
chapter it beat fine-tuning at k = 2 and 5 in domain A.

**Checklist: your answer should mention**
- [ ] ★ four distinct reasons, each tied to a fact in the report, with what to try first
- [ ] **domain distance**: source and target too different, so frozen features do not transfer (domain C of section 8.5); test, do not assume
- [ ] **learning rate**: one high rate for all layers destroys the pretrained features; use discriminative rates or two stages
- [ ] **batch norm** with batch size 4: running statistics still change when "frozen"; keep them in eval mode
- [ ] **normalisation**: use the pretrained network's own mean and std, not the target set's
- [ ] ★ small validation set: 0.60 vs 0.55 is noise; report several seeds/splits with spread
- [ ] frozen wins when the target looks like the source and labels are very scarce (domain A)

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
