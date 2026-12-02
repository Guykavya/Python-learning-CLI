## Hint 1

Which dimension of `(N, H, W, C)` has to move to position 1? `reshape` gives the right shape too: why would it put the wrong numbers
there? Try both on the example and compare `x[0, :, :, 0]`.

## Hint 2

`permute(0, 3, 1, 2)` moves the axes; `.float() / 255` scales. For the statistics, "per channel" means: reduce over every dimension
**except** dimension 1, so `dim=(0, 2, 3)`. To subtract a `(C,)` vector from a `(N, C, H, W)` tensor, give it the shape `(1, C, 1, 1)`
(`mean[None, :, None, None]` or `mean.view(1, -1, 1, 1)`).

## Hint 3

```text
to_nchw(b)        = b.permute(0, 3, 1, 2).float() / 255
channel_stats(x)  = x.mean(dim=(0, 2, 3)), x.std(dim=(0, 2, 3), correction=0)
normalise(x, m, s) = (x - m.view(1, -1, 1, 1)) / s.view(1, -1, 1, 1)
prepare: tr, va = to_nchw(train_u8), to_nchw(val_u8); m, s = channel_stats(tr)   # train only
         return normalise(tr, m, s), normalise(va, m, s), m, s
```
