- **`torch.save(model, path)`.** Pickles the object: loading needs the same class at the same import path, and `weights_only=True`
  refuses it.
- **`torch.load(path)` without `weights_only=True`** on a file from someone else: a pickle can run arbitrary code.
- **Forgetting `eval()`.** Dropout and batch norm then behave as in training and predictions are noisy.
- **`strict=False` to make the mismatch go away.** The model then silently keeps random weights for the layers that did not match.
- **Catching every exception.** A missing file (`FileNotFoundError`) should stay a missing-file error, not become "architecture mismatch".
