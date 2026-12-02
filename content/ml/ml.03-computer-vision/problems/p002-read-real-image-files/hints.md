## Hint 1

What does `Image.open(p).mode` say for each test file? Which single call makes every mode look the same? And in which order does
`im.resize(...)` want the two numbers?

## Hint 2

`np.asarray(im)` of an RGB image has shape `(H, W, 3)`, `uint8`. Turn it into a tensor, move the channel axis to the front
(`permute(2, 0, 1)`) and scale. Compare `im.size` (which is `(W, H)`) with `(width, height)` before deciding to resize.

## Hint 3

```text
h, w = size
with Image.open(path) as im:
    im = im.convert("RGB")
    if im.size != (w, h): im = im.resize((w, h), Image.Resampling.BILINEAR)
    a = np.asarray(im)                                   # (h, w, 3) uint8
return torch.from_numpy(a.copy()).permute(2, 0, 1).float() / 255
```
