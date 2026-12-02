## Hint 1

Build the angles as a `(T, C/2)` table: one row per position, one column per wave. Which tensor of shape `(T, 1)` and which of shape
`(C/2,)` broadcast to that?

## Hint 2

The exponent of wave `i` is `2i / C`, and `2i` runs over `0, 2, 4, …, C-2`: that is `torch.arange(0, C, 2)`. Write the sines into
`pe[:, 0::2]` and the cosines into `pe[:, 1::2]`.

## Hint 3

```text
pos = arange(T)[:, None].float(); i = arange(0, C, 2).float()
angle = pos / 10000 ** (i / C)
pe = zeros(T, C); pe[:, 0::2] = sin(angle); pe[:, 1::2] = cos(angle)
```
