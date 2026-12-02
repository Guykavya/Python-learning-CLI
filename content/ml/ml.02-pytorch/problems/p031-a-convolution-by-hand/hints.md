## Hint 1

How many positions can the top-left corner of a `kh × kw` window take in an `H × W` image, without leaving the image? That is the
output size. What is the patch under the window at position `(i, j)`?

## Hint 2

The patch is `img[i:i + kh, j:j + kw]`, a `(kh, kw)` tensor. Multiply it element-wise by the kernel (no flipping) and sum. Two loops
over `i` and `j` fill the output.

## Hint 3

```text
out = empty(H - kh + 1, W - kw + 1)
for i in range(H - kh + 1):
    for j in range(W - kw + 1):
        out[i, j] = (img[i:i+kh, j:j+kw] * kernel).sum()
return out
```
