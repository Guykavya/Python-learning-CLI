## Walk-through

**8 bits.** `qmax = 127`, the peak is `2.54`, so `scale = 2.54 / 127 = 0.02` and the line prints `bits 8 scale 0.0200`.
`values / scale = [-50, 15, 25, 127]` (each one is an exact multiple, so rounding changes nothing). `back = q * 0.02` is the original
array again: `-1.0000 0.3000 0.5000 2.5400`, and the largest error is `0.0000`.

**4 bits.** `qmax = 7`, `scale = 2.54 / 7 = 0.362857`, printed `0.3629`.

| value | `value / scale` | `q` | `back = q * scale` | error |
|---:|---:|---:|---:|---:|
| -1.0 | -2.7559 | -3 | -1.0886 | 0.0886 |
| 0.3 | 0.8268 | 1 | 0.3629 | 0.0629 |
| 0.5 | 1.3780 | 1 | 0.3629 | 0.1371 |
| 2.54 | 7.0 | 7 | 2.5400 | 0.0000 |

The largest error is `0.1371`.

## The lesson

With 8 bits the step is 0.02 and these values happen to sit on the grid, so nothing is lost. With 4 bits the step is 0.3629 and the
values 0.3 and 0.5, which are different, end up as the **same** integer 1: information is gone. The largest error, 0.1371, is below half a
step (`0.3629 / 2 = 0.1814`), as it must be. The peak value 2.54 is always exact, because it defines the scale.
