- **Keeping uint8.** `torch.from_numpy(X).view(-1, 1, 8, 8)` has dtype `uint8`; `/ 16` then gives float32, but `// 16` gives 0 or 1.
  Integer tensors cannot hold 0.5.
- **Forgetting the channel dimension.** `(N, 8, 8)` looks like an image but `nn.Conv2d` reads it as one image with N channels.
- **Dividing by 255.** That is the rule for 8-bit photos; these digits go up to 16, so the largest value would be 0.06.
- **Writing into a view of `X`.** `torch.from_numpy(X)` shares memory; an in-place change on it changes the caller's array (section 1.5).
- **float64.** `torch.from_numpy(X / 16.0)` is float64 (NumPy's default) and later raises "expected m1 and m2 to have the same dtype".
