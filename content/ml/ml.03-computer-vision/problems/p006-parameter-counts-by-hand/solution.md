## Walk-through

| layer | weight shape | weights | bias | total |
|---|---|---|---|---|
| `Conv2d(3, 16, 3)` | (16, 3, 3, 3) | 432 | 16 | **448** |
| `Conv2d(16, 32, 1)` | (32, 16, 1, 1) | 512 | 32 | **544** |
| `Conv2d(32, 32, 3, groups=32)` | (32, 1, 3, 3) | 288 | 32 | **320** |
| `Conv2d(32, 64, 3, bias=False)` | (64, 32, 3, 3) | 18,432 | 0 | **18432** |
| depthwise (no bias) + `Conv2d(32, 64, 1)` | (32, 1, 3, 3) and (64, 32, 1, 1) | 288 + 2,048 | 64 | **2400** |
| `BatchNorm2d(64)` | `weight` (64,), `bias` (64,) | | | **128** |

## The lesson

A regular `Conv2d(32, 64, 3)` has 18,496 parameters; the depthwise-separable pair does the same job (spatial filtering, then channel
mixing) with 2,400, about 7.7 times fewer. That is the trick behind mobile networks (section 2.5). Batch norm's running statistics are
**buffers**: saved in the `state_dict`, but not counted by `parameters()` and never touched by the optimiser (section 3.2).
