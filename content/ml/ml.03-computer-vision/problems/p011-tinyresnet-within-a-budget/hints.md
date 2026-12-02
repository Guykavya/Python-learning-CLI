## Hint 1

Count before you train. Where do most of the parameters sit: in the stem, the blocks at width 16, the down-sampling block, or the head?
Why does the head cost only `w2 · n_classes + n_classes` parameters?

## Hint 2

`ResBlock(16, 16)` has 4,672 parameters, `ResBlock(16, 32, 2)` 14,528; the stem 176 (144 conv + 32 BN) and the head 330: 19,706 in total.
Build `features` as a list of layers and wrap it in `nn.Sequential(*layers)`; the `range(blocks_per_stage - 1)` part adds nothing for
the default.

## Hint 3

```text
layers = [Conv2d(1, w1, 3, padding=1, bias=False), BatchNorm2d(w1), ReLU()]
layers += [ResBlock(w1, w1) for _ in range(blocks_per_stage)]
layers += [ResBlock(w1, w2, stride=2)] + [ResBlock(w2, w2) for _ in range(blocks_per_stage - 1)]
self.features = Sequential(*layers)
self.head = Sequential(AdaptiveAvgPool2d(1), Flatten(), Linear(w2, n_classes))
forward: head(features(x))
```
