- **Returning only `grad_x`.** `backward` must return as many values as `forward` has inputs after `ctx`; PyTorch raises
  "function backward returned an incorrect number of gradients".
- **Saving the output instead of the input.** The mask then compares clamped values, which are always inside `[lo, hi]`, so the
  gradient is never zeroed.
- **`ctx.save_for_backward(lo, hi)`.** Only tensors go through `save_for_backward`; floats go on `ctx` as attributes.
- **`x.clamp_(lo, hi)` in forward.** It changes the caller's tensor in place.
- **A strict `<`.** Values exactly at `lo` or `hi` are inside; `torch.clamp`'s own gradient also passes there.
- **Testing in float32.** `gradcheck` needs float64; in float32 it reports false failures.
