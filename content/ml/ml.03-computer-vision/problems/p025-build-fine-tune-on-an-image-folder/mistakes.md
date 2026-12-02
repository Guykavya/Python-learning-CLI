- **Replacing the head before `load_state_dict`.** The checkpoint's `head.3.weight` has 5 rows, the new head another size:
  "size mismatch for head.3.weight".
- **Freezing with `requires_grad=False` only.** The batch-norm running statistics still move in train mode; the test compares the whole
  extractor with the pretrained one, buffers included.
- **Unsorted `iterdir()`.** The order of files and classes then depends on the file system, and labels differ between machines; the
  artefact's class names no longer match the head's outputs.
- **`Image.open(...)` without `.convert("L")`.** The RGB files give `(3, 8, 8)` arrays; `torch.stack` fails on the mixed shapes.
- **Normalising with the target folder's own statistics.** A pretrained network expects the statistics it was trained with (section
  1.2): use the bundle's `mean` and `std`, in the dataset and in the `Predictor`.
- **Resizing in `predict`.** A 9x9 image is most likely a different kind of input; raise `ValueError` so the caller notices.
- **A random split that ignores the classes.** With 20 images per class some class can end with 2 test images and another with 6; the
  test requires exactly 4 per class.
