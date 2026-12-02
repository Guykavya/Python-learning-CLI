## Hint 1

What is the largest integer you may use with 8 signed bits if the range must be symmetric around 0? Which value of the array should map to it?

## Hint 2

Step by step: find the peak `max(abs(v))`, divide by `qmax` to get the scale, divide every value by the scale, round, clip to
`[-qmax, qmax]`, and cast to `int8`. What happens to the scale when the peak is 0?

## Hint 3

```text
qmax = 2 ** (bits - 1) - 1
peak = max(abs(values))
scale = peak / qmax   if peak > 0 else 1.0
q = clip(round(values / scale), -qmax, qmax).astype(int8)
dequantise: q.astype(float32) * float32(scale)
```
