# The output-size formula

Chapter section 2.1. Along one spatial dimension a convolution or pooling layer with kernel `k`, padding `p`, stride `s` and dilation `d`
turns `n` positions into

```
out = floor( (n + 2p - d(k - 1) - 1) / s ) + 1
```

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first. The size flows from one
layer into the next.

```python
def out_size(n, k, p=0, s=1, d=1):
    return (n + 2 * p - d * (k - 1) - 1) // s + 1


layers = [
    ("conv k3 p1", 3, 1, 1, 1),
    ("conv k3 s2", 3, 0, 2, 1),
    ("maxpool k2 s2", 2, 0, 2, 1),
    ("conv k3 p2 d2", 3, 2, 1, 2),
    ("conv k5", 5, 0, 1, 1),
]
n = 28
for name, k, p, s, d in layers:
    n = out_size(n, k, p, s, d)
    print(name, "->", n)
print(out_size(8, 3, 1, 2), out_size(7, 3, 1, 2))
```

## Example

`out_size(32, 7, 3, 2)` is `(32 + 6 - 6 - 1) // 2 + 1 = 31 // 2 + 1 = 15 + 1 = 16`, the size after the first layer of a ResNet on a
32-pixel image.

## After you answer

A dilated `3x3` kernel with `d = 2` covers how many pixels from end to end? Which padding keeps the size of a stride-1 layer with that
kernel unchanged?
