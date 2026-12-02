# Read real image files

Chapter section 1.3. Real datasets are folders of files, and those files are not all alike: most are RGB, a few are grayscale (`"L"`),
some PNGs carry an alpha channel (`"RGBA"`), some use a palette (`"P"`). A loader that forgets to convert breaks on the odd ones, or
worse, silently trains on a mix of shapes.

Write `load_image(path, size)` in `solution.py`:

- `path` is a `str` or a `pathlib.Path` to an image file; `size = (height, width)`.
- Open the file with Pillow and convert it to `"RGB"` (a grey image becomes three equal channels; an alpha channel is dropped).
- If the image is not already `height x width`, resize it with `Image.Resampling.BILINEAR`. Careful: Pillow's `resize` and `.size`
  use **(width, height)**, the opposite order.
- Return a `float32` tensor of shape `(3, height, width)` with values in `[0, 1]` (divide by 255), channel order R, G, B.
- Close the file (use `with Image.open(path) as im:`); on Windows an open file cannot be deleted or replaced.

Use Pillow, NumPy and torch only (no torchvision, which is not installed; no scikit-learn, SciPy or pandas, track note M1).

## Example

```python
arr = np.array([[0, 255, 51], [102, 0, 255]], dtype=np.uint8)            # 2 rows, 3 columns
Image.fromarray(arr, mode="L").save("grey.png")
x = load_image("grey.png", (2, 3))
x.shape        # torch.Size([3, 2, 3])
x[0]           # tensor([[0.0000, 1.0000, 0.2000], [0.4000, 0.0000, 1.0000]])
torch.equal(x[0], x[2])                                                   # True: the grey channel copied three times
load_image("grey.png", (4, 6)).shape                                      # torch.Size([3, 4, 6])
```
