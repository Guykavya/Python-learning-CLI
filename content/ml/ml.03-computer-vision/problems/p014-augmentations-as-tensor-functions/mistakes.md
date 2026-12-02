- **`torch.roll`** for the shift: content leaving one side re-enters on the other, so the "fill with zeros" test fails.
- **One random shift for the whole batch.** Every image moves the same way; the test asks for different shifts across 64 images.
- **Drawing from the global generator** (`torch.randint(..., (N,))` without `generator=gen`): two calls with the same seed differ.
- **Modifying the input**: `x[n, :, ...] = fill` on `x` itself instead of a clone; the caller's data is destroyed.
- **Cutout squares that stick out of the image** (`randint(0, H)` instead of `randint(0, H - size + 1)`): fewer than `size²` pixels
  get erased.
- **`compose` that calls the functions in reverse order**, or forgets to pass `gen`.
