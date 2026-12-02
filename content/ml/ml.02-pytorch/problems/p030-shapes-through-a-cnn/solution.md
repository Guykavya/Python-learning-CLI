## Walk-through

| step | channels | side | printed |
|---|---|---|---|
| `conv1` (k=3, p=1) | 8 | `8 + 2 − 3 + 1 = 8` | `(5, 8, 8, 8)` |
| pool | 8 | 4 | `(5, 8, 4, 4)` |
| `conv2` (k=3, p=0) | 16 | `4 − 3 + 1 = 2` | `(5, 16, 2, 2)` |
| pool | 16 | 1 | `(5, 16, 1, 1)` |
| `flatten(1)` | | | `(5, 16)` |
| parameters | `8·1·9 + 8 = 80`, `16·8·9 + 16 = 1168` | | `80 1168` |
| stride 2, p=1 | 4 | `floor(7/2) + 1 = 4` | `(5, 4, 4, 4)` |

## The lesson

Write the shape after every layer as a comment when you design a CNN; the size after `flatten` decides the first `Linear`
(`nn.Linear(16, 10)` here). With `padding=1` in `conv2`, the side stays 4, the pool gives 2, and the flatten gives `16 · 2 · 2 = 64`,
so the head would need `nn.Linear(64, 10)`, which is the chapter's `SmallCNN` layout. Note that `conv2` alone has 15 times the
parameters of `conv1`, because it sees 8 input channels.
