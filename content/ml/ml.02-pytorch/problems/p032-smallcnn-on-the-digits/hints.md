## Hint 1

Write the shape after every layer: `(N, 1, 8, 8)` → conv → ? → pool → ? → conv → ? → pool → ? → flatten → ?. Which number must the
final `Linear` take as its input size?

## Hint 2

With padding 1 a 3×3 conv keeps the side; each `MaxPool2d(2)` halves it: 8 → 4 → 2. After the second stage the shape is
`(N, c2, 2, 2)`, so the flatten gives `c2 * 4` features. `BatchNorm2d(c)` takes the number of channels.

## Hint 3

```text
features = Sequential(Conv2d(1, c1, 3, padding=1), BatchNorm2d(c1), ReLU(), MaxPool2d(2),
                      Conv2d(c1, c2, 3, padding=1), BatchNorm2d(c2), ReLU(), MaxPool2d(2))
head = Sequential(Flatten(), Dropout(dropout), Linear(c2 * 2 * 2, n_classes))
forward: head(features(x))
```
