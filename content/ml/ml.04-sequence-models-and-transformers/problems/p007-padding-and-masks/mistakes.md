- **Padding on the left** when the test expects the right: the ids and the mask are mirrored.
- **Dividing by `T`** (or using `x.mean(1)`): short sequences are pulled towards the pad values. The test that puts 100 at a pad
  position catches it.
- **Mask without the trailing axis**: `x * mask` with `x` `(B, T, D)` and `mask` `(B, T)` fails to broadcast (or broadcasts wrongly
  when `T == D`).
- **Integer division or a `bool` sum**: convert the mask to `x`'s dtype before summing, so the result stays `float64` when `x` is.
- **Believing `padding_idx` replaces the mask**: it only fixes the pad row of the table, not the averages that include it.
