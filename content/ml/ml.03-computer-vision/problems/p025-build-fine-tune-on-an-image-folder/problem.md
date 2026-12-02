# Build: fine-tune on an image folder

Chapter section 9, the module project in miniature. Someone hands you **a folder of images** (one sub-folder per class, a few files in
the wrong colour mode, a stray text file) and **a pretrained checkpoint** for a small CNN. Build the pipeline a colleague could run and
trust: read the folder, split it hygienically, fine-tune, and package a predictor.

## The pretrained bundle

A file written with `torch.save` (load it with `torch.load(path, weights_only=True)`), a dict with:
`"state_dict"` (weights of the network below), `"channels"` `(16, 32)`, `"n_source_classes"` (the source task's classes),
`"mean"` and `"std"` (the normalisation used in pretraining, for pixels scaled to `[0, 1]`), `"size"` (images are `size x size`, here 8).

The architecture is documented, as a model zoo would document it, and is already in your `starter.py`: the chapter's `SmallCNN`
(section 9.3) with `features` = two conv blocks (`Conv2d(bias=False)` → `BatchNorm2d` → `ReLU`, the first block followed by
`MaxPool2d(2)`) and `head` = `AdaptiveAvgPool2d(1)` → `Flatten` → `Dropout(0.0)` → `Linear(c2, n_classes)`. Keep it exactly so, or the
checkpoint will not load.

## What to write in `solution.py`

1. **`ImageFolderDataset(root, mean=0.0, std=1.0)`**, a `torch.utils.data.Dataset`. Attributes: `classes` (the sorted names of the
   sub-folders), `files` (paths, sorted within each class, classes in order), `labels` (a list of ints: the index of the file's folder in
   `classes`). Only files ending in `.png`, `.jpg` or `.jpeg` (any letter case) count. Item `i` is `(x, label)` where `x` is a `float32`
   tensor `(1, H, W)`: the image converted to grayscale (`"L"`, whatever mode the file has), divided by 255, then `(x - mean) / std`.
   Raise `ValueError` if there are fewer than two class folders or a class folder has no image.
2. **`split_indices(labels, seed=0, val=0.2, test=0.2)`**: a **stratified** split by item. For each class (in sorted order of the label
   values), shuffle its indices with `np.random.default_rng(seed)` and take `max(1, round(n·test))` for test, then `max(1, round(n·val))`
   for validation, the rest for training. Return three sorted lists `(train, val, test)`.
3. **`fit(bundle_path, dataset, split, strategy="head", epochs=30, seed=0)`**: build `SmallCNN(n_source_classes, channels)`, load the
   bundle's `state_dict`, **then** replace `head[-1]` by a new `Linear` with `len(dataset.classes)` outputs. Train on the items of
   `split[0]` for `epochs` epochs (mini-batches of 16, shuffled with a `torch.Generator` seeded with `seed`; call
   `torch.manual_seed(seed)` first so the new head is reproducible too):
   - `strategy="head"`: freeze the features **and** keep their batch-norm layers in eval mode (`train_mode(model, bn_fixed=True)`,
     p022); train the head only (Adam, lr `1e-2`).
   - `strategy="finetune"`: everything trains, with two parameter groups (p023): features lr `1e-3`, head lr `1e-2` (Adam).
   - anything else: `ValueError`. Return the model in **eval mode**.
4. **`save_artifact(path, model, bundle_path, classes)`**: one file holding the model's `state_dict`, the `channels`, the class names,
   and the bundle's `mean`, `std` and `size`.
5. **`Predictor(path)`** loads such a file; `predict(image)` takes a path or a PIL image and returns `{"label": <class name>,
   "confidence": <probability of that class, a float>}`. It converts to grayscale and raises `ValueError` if the image is not
   `size x size` (never resize silently).

Use torch, NumPy and Pillow only: no torchvision (not installed), no scikit-learn, SciPy or pandas (track note M1).

## What the test does

It writes **20 PNGs for each of 5 classes** (8x8 digits 5 to 9, folders `eight`, `five`, `nine`, `seven`, `six`; two RGB files, one RGBA
file with an upper-case `.PNG`, and a `notes.txt`) into a temporary folder, and "pretrains" the source network itself on the digits
**0 to 4** (150 steps), so the source and target classes never overlap. Then it checks:

- the dataset (classes, labels, normalisation, odd colour modes, the text file ignored);
- the split (disjoint, all items used, exactly 12/4/4 per class, seeded);
- `strategy="head"` leaves the **whole** extractor, weights and batch-norm statistics, exactly as pretrained;
- `strategy="finetune"` moves the extractor;
- `strategy="finetune"`, 30 epochs, on split seeds 0, 1, 2: test accuracy **≥ 0.60 on every seed and ≥ 0.75 on average** (20 test
  images per seed; chance is 0.20). The reference scored 0.95, 0.95 and 0.80 when the problem was written; on six seeds its worst
  was 0.75;
- the artefact reloads into a `Predictor` that agrees with the in-memory model on every test image, accepts a PIL image, and rejects a
  9x9 image with `ValueError`.

The whole test runs in about 5 seconds.

## Example

```python
ds = ImageFolderDataset("custom_digits", mean=0.30, std=0.38)
ds.classes                                  # ['eight', 'five', 'nine', 'seven', 'six']
len(ds), ds[0][0].shape                     # (100, torch.Size([1, 8, 8]))
tr, va, te = split_indices(ds.labels, seed=0)
len(tr), len(va), len(te)                   # (60, 20, 20)
model = fit("pretrained_bundle.pt", ds, (tr, va, te), strategy="finetune")
save_artifact("classifier.pt", model, "pretrained_bundle.pt", ds.classes)
Predictor("classifier.pt").predict(ds.files[te[0]])    # {'label': 'eight', 'confidence': 0.98...} for the test's data
```

The validation split is not used by `fit` here; in the chapter it chooses the best epoch and the strategy (sections 9.3 and 9.5).
