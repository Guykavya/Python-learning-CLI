- **`reshape(N, C, H, W)` instead of `permute`.** The shape is right, the numbers are scrambled: colour values from neighbouring pixels
  become "channels". The test message "pixel batch[n, h, w, c] must end up at [n, c, h, w]" points here.
- **`batch.permute(...) / 255` on a `uint8` tensor without `.float()` first** works in recent PyTorch (true division gives floats),
  but `//` or an in-place `/=` would not. Convert explicitly.
- **`x.mean()` over everything.** One number for all channels; the test expects a `(C,)` tensor.
- **The default `x.std()`.** It divides by `n - 1`; the statement asks for the population value (`correction=0`).
- **Statistics from train and validation together** (or from validation for the validation split). That leaks information about the
  data you evaluate on; the test checks that `prepare` returns the training statistics.
