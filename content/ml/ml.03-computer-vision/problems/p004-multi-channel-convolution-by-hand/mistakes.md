- **`torch.zeros(...)` without `dtype=x.dtype`.** The output is float32 and differs from the float64 reference by ~1e-7, far above
  the test's 1e-10.
- **Looping over input channels and adding them separately with the bias inside the loop.** The bias is then added `C_in` times.
- **Window starting at `i` instead of `i * stride`.** Stride 1 passes, stride 2 fails.
- **`H_out` for both dimensions.** The non-square test (5 x 9) catches it.
- **Flipping the kernel** (a "true" convolution). PyTorch computes a cross-correlation; the values no longer match.
