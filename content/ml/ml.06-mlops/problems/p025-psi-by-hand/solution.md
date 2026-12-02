## Walk-through

**Scenario 1** (`ref = [0.5, 0.3, 0.2]`, `cur = [0.3, 0.3, 0.4]`):

| bin | `(cur - ref)` | `ln(cur / ref)` | term |
|---|---|---|---|
| 1 | `-0.2` | `ln 0.6 = -0.5108` | `0.1022` |
| 2 | `0` | `ln 1 = 0` | `0.0000` |
| 3 | `+0.2` | `ln 2 = 0.6931` | `0.1386` |

The sum is `0.2408`, and `0.1 <= 0.2408 < 0.25` gives `moderate`.

**Scenario 2** (`cur = [0.0, 0.5, 0.5]`): bin 1 is clipped to `1e-4`. Its term is `(0.0001 - 0.5) * ln(0.0001 / 0.5)
= (-0.4999) * (-8.5172) = 4.2577` (the printed `cur 0.00` is the original share). Bin 2: `0.2 * ln(5/3) = 0.2 * 0.5108 = 0.1022`.
Bin 3: `0.3 * ln 2.5 = 0.3 * 0.9163 = 0.2749`. Sum `4.6348`, `major`.

**swapped**: exchanging `ref` and `cur` gives the same terms (`(q - p) * ln(q / p)` does not change when `p` and `q` are swapped), so
`0.2408` again.

## The lesson

PSI grows fast when a bin that used to hold data becomes (almost) empty, or the reverse: one vanished bin contributes 4.26, forty
times a moderate shift. That is a feature (a category that disappeared is a real change: maybe an upstream bug) and a trap (the `eps`
you choose decides how large the number is). PSI is symmetric, so it does not tell you which sample is the "normal" one.
