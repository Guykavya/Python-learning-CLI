## Hint 1

Do the parts in the order of the tests: dataset, split, `fit` with `"head"`, `fit` with `"finetune"`, artefact. For each, ask: what must
be **remembered** (the class order, the normalisation, the image size) so that a later step, or another program, does exactly the same
thing?

## Hint 2

- Dataset: `sorted(d.name for d in root.iterdir() if d.is_dir())`; per class `sorted(p for p in folder.iterdir() if p.suffix.lower() in
  {".png", ".jpg", ".jpeg"})`. Item: `with Image.open(f) as im: a = np.asarray(im.convert("L"), dtype=np.float32) / 255`.
- `fit`: load the state dict **before** replacing the head (the checkpoint's head has `n_source_classes` outputs). Stack the training
  items into one tensor once; 60 images fit easily in memory.
- `"head"`: after `model.train()` put every `_BatchNorm` back into eval mode, every epoch.

## Hint 3

```text
fit:
    torch.manual_seed(seed); b = torch.load(bundle_path, weights_only=True)
    model = SmallCNN(b["n_source_classes"], b["channels"]); model.load_state_dict(b["state_dict"])
    model.head[-1] = Linear(model.head[-1].in_features, len(dataset.classes))
    X = stack(items of split[0]); y = their labels
    head:     features frozen; opt = Adam(head params, 1e-2); bn_fixed = True
    finetune: opt = Adam([{features, lr 1e-3}, {head, lr 1e-2}]); bn_fixed = False
    for each epoch: train_mode(model, bn_fixed); perm = randperm(len(X), generator=g)
        for batches of 16: zero_grad, cross_entropy, backward, step
    return model.eval()
Predictor.predict: to tensor with the artefact's mean/std; check im.size == (size, size); softmax; argmax -> class name
```
