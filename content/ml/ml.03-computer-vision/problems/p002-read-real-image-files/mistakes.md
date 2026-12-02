- **No `convert`.** A grey PNG gives a `(H, W)` array, an RGBA one `(H, W, 4)`: the shape check fails, or a later `torch.stack` does.
- **`im.resize((h, w))`.** Pillow wants `(width, height)`; a non-square image comes out transposed in size, `(3, 6, 4)` instead of
  `(3, 4, 6)`.
- **`reshape(3, h, w)` instead of `permute(2, 0, 1)`.** Right shape, scrambled colours (test "channel 0 must be the red channel").
- **Forgetting to divide by 255**, or dividing a `uint8` tensor with `//`: values outside `[0, 1]`, or all zeros.
- **Leaving the file open.** Harmless on Linux, but on Windows the file cannot then be deleted or overwritten by the same program.
